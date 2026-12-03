#!/usr/bin/env python3
"""Mechanical checks for a quality-control (QC) audit of a statistics manuscript.

Subcommands:
  extract PDF [--outdir DIR]
      Extract text with pdftotext in both -layout and -raw modes, one page at a
      time, with "=== PDF page N ===" markers so every finding can cite a page.
      Writes <stem>_layout.txt and <stem>_raw.txt.

  xref MAIN_TXT SUPP_TXT
      Resolve cross-references between the main text and the supplement:
      references to objects that are never defined (dangling) and defined
      tables, figures and algorithms that are never cited (orphans).

  se CSV [--tol 0.35]
      Standard error against rate for tables printed as "p (SE)". CSV columns:
      label,p,se. Infers the replication count R from the bulk of the table via
      R = p(1-p)/SE^2 and flags entries whose SE does not fit their rate.

  rate CSV [--expected -0.5] [--tol 0.15]
      Convergence-rate check. CSV columns: n,value[,group]. Fits the slope of
      log(value) on log(n) for each group and compares it with the expected
      exponent (for example -0.5 for root-n behaviour).

Every hit is a candidate: confirm it on the rendered page before reporting it.
"""
import argparse
import csv
import math
import re
import shutil
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

OBJ = r"(Section|Table|Figure|Fig\.|Remark|Algorithm|Lemma|Theorem|Proposition|Corollary|Assumption|Condition|Appendix|Equation|Definition)s?"
NUM = r"\(?((?:S\.?\s?)?[A-Z]?\d+(?:\.\d+)*)\)?"
RANGE_SEP = r"\s*(?:–|—|-|to|and|,)\s*"


# ---------------------------------------------------------------- extract ---
def cmd_extract(args):
    pdf = Path(args.pdf)
    if not shutil.which("pdftotext") or not shutil.which("pdfinfo"):
        sys.exit("pdftotext/pdfinfo not found: install poppler-utils")
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    outdir = Path(args.outdir or pdf.parent)
    outdir.mkdir(parents=True, exist_ok=True)
    for mode in ("layout", "raw"):
        chunks = []
        for p in range(1, pages + 1):
            txt = subprocess.run(["pdftotext", f"-{mode}", "-f", str(p), "-l", str(p), str(pdf), "-"],
                                 capture_output=True, text=True).stdout
            chunks.append(f"=== PDF page {p} ===\n{txt}")
        out = outdir / f"{pdf.stem}_{mode}.txt"
        out.write_text("\n".join(chunks))
        print(f"wrote {out}")
    print(f"{pages} pages. Markers are PDF page numbers; record the offset to printed page numbers.")


# ------------------------------------------------------------------- xref ---
def norm_id(s):
    s = re.sub(r"\s+", "", s)
    return re.sub(r"^S\.", "S", s)


def kind_of(word):
    w = word.rstrip("s").rstrip(".")
    return {"Fig": "Figure"}.get(w, w)


def paged(text):
    """Yield (page, line) using the extract markers when present."""
    page = None
    for line in text.splitlines():
        m = re.match(r"=== PDF page (\d+) ===", line)
        if m:
            page = int(m.group(1))
            continue
        yield page, line


def find_refs(text):
    """Return Counter of (kind, id) and first page seen, expanding simple ranges."""
    refs, where = Counter(), {}
    pat = re.compile(OBJ + r"\s+" + NUM + r"((?:" + RANGE_SEP + NUM + r")*)")
    for page, line in paged(text):
        for m in pat.finditer(line):
            if not line[:m.start()].strip() and re.match(r"\s*[:.|]", line[m.end():]):
                continue  # a caption defining the object, not a citation of it
            kind = kind_of(m.group(1))
            ids = [norm_id(m.group(2))]
            tail = m.group(3) or ""
            parts = [norm_id(x) for x in re.findall(NUM, tail)]
            seps = re.findall(RANGE_SEP, tail)
            prev = ids[0]
            for sep, nxt in zip(seps, parts):
                a, b = re.match(r"(\D*)(\d+)$", prev), re.match(r"(\D*)(\d+)$", nxt)
                if sep.strip() in ("–", "—", "-", "to") and a and b and a.group(1) == b.group(1) and int(b.group(2)) >= int(a.group(2)):
                    ids += [f"{a.group(1)}{k}" for k in range(int(a.group(2)) + 1, int(b.group(2)) + 1)]
                else:
                    ids.append(nxt)
                prev = nxt
            for i in ids:
                refs[(kind, i)] += 1
                where.setdefault((kind, i), page)
    return refs, where


def find_defs(text):
    """Captions and headed objects: lines starting 'Table S3:' / 'Figure 2.' / 'Algorithm 1'."""
    defs = {}
    pat = re.compile(r"^\s*(Table|Figure|Fig\.|Algorithm)\s+" + NUM + r"\s*[:.|]")
    for page, line in paged(text):
        m = pat.match(line)
        if m:
            defs.setdefault((kind_of(m.group(1)), norm_id(m.group(2))), page)
    return defs


def cmd_xref(args):
    main_t, supp_t = Path(args.main).read_text(errors="replace"), Path(args.supp).read_text(errors="replace")
    refs_m, where_m = find_refs(main_t)
    refs_s, where_s = find_refs(supp_t)
    defs_m, defs_s = find_defs(main_t), find_defs(supp_t)
    defined = {**defs_m, **defs_s}
    floats = ("Table", "Figure", "Algorithm")

    def label(k):
        return f"{k[0]} {k[1]}"

    print(f"Defined in main: {len(defs_m)} floats; in supplement: {len(defs_s)} floats")
    print(f"Distinct references: main {len(refs_m)}, supplement {len(refs_s)}\n")

    print("## Dangling: referenced tables/figures/algorithms with no caption found")
    hits = 0
    for src, refs, where in (("main", refs_m, where_m), ("supplement", refs_s, where_s)):
        for k in sorted(refs):
            if k[0] in floats and k not in defined:
                hits += 1
                print(f"  {label(k)}  (cited in {src}, first on PDF page {where[k]})")
    print(f"  -- {hits} candidate(s)\n")

    print("## Orphans: captioned objects never cited in either file")
    hits = 0
    all_refs = refs_m + refs_s
    for k, page in sorted(defined.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if all_refs[k] == 0:
            src = "supplement" if k in defs_s else "main"
            hits += 1
            print(f"  {label(k)}  (defined in {src}, PDF page {page})")
    print(f"  -- {hits} candidate(s)\n")

    print("## Main-text references into the supplement (check each target says what the citing text claims)")
    for k in sorted(refs_m):
        if k[1].startswith("S") or k[0] == "Appendix":
            if k[0] not in floats:
                status = "check by reading"
            else:
                status = "caption found" if k in defined else "NO CAPTION FOUND"
            print(f"  {label(k)} x{refs_m[k]}  first on PDF page {where_m[k]}  [{status}]")
    print("\nSection, theorem and equation targets are listed but not resolved automatically: check them by reading.")


# --------------------------------------------------------------------- se ---
def read_rows(path, cols):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    missing = [c for c in cols if rows and c not in rows[0]]
    if missing:
        sys.exit(f"{path}: missing column(s) {missing}; expected {cols}")
    return rows


def cmd_se(args):
    rows = read_rows(args.csv, ["label", "p", "se"])
    data = [(r["label"], float(r["p"]), float(r["se"])) for r in rows]
    usable = [p * (1 - p) / se ** 2 for _, p, se in data if 0 < p < 1 and se > 0]
    if not usable:
        sys.exit("No rows with 0 < p < 1 and se > 0")
    R = statistics.median(usable)
    print(f"Inferred replication count R ~ {R:.0f} (median of p(1-p)/SE^2 over {len(usable)} rows)")
    print(f"Flagging rows whose printed SE differs from sqrt(p(1-p)/R) by more than {args.tol:.0%}\n")
    flagged = 0
    for lab, p, se in data:
        exp = math.sqrt(max(p * (1 - p), 1e-12) / R)
        if exp > 0 and abs(se - exp) / exp > args.tol:
            disc = 1 - 4 * se ** 2 * R
            q = (1 + math.sqrt(disc)) / 2 if disc >= 0 else None
            cand = f"rates matching the printed SE: {1 - q:.3f} or {q:.3f}" if q is not None else "no rate matches the printed SE"
            print(f"  {lab}: p={p} SE={se}  expected SE={exp:.4f}  ({cand})")
            flagged += 1
    print(f"\n{flagged} flagged row(s). A flagged row may be a transposed digit, a different R, or a typo in the SE.")


# ------------------------------------------------------------------- rate ---
def slope(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else float("nan")


def cmd_rate(args):
    rows = read_rows(args.csv, ["n", "value"])
    groups = defaultdict(list)
    for r in rows:
        groups[r.get("group") or "all"].append((float(r["n"]), float(r["value"])))
    print(f"Expected exponent {args.expected} (value proportional to n^{args.expected})\n")
    for g, pts in groups.items():
        pts = sorted(pts)
        if len(pts) < 2 or any(n <= 0 or v <= 0 for n, v in pts):
            print(f"  {g}: need at least two rows with positive n and value")
            continue
        lx, ly = [math.log(n) for n, _ in pts], [math.log(v) for _, v in pts]
        b = slope(lx, ly)
        local = [ (ly[i + 1] - ly[i]) / (lx[i + 1] - lx[i]) for i in range(len(pts) - 1)]
        flag = "  <-- differs from expected" if abs(b - args.expected) > args.tol else ""
        print(f"  {g}: fitted exponent {b:.3f}; successive exponents {', '.join(f'{s:.2f}' for s in local)}{flag}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract"); e.add_argument("pdf"); e.add_argument("--outdir")
    x = sub.add_parser("xref"); x.add_argument("main"); x.add_argument("supp")
    s = sub.add_parser("se"); s.add_argument("csv"); s.add_argument("--tol", type=float, default=0.35)
    r = sub.add_parser("rate"); r.add_argument("csv"); r.add_argument("--expected", type=float, default=-0.5)
    r.add_argument("--tol", type=float, default=0.15)
    args = ap.parse_args()
    {"extract": cmd_extract, "xref": cmd_xref, "se": cmd_se, "rate": cmd_rate}[args.cmd](args)


if __name__ == "__main__":
    main()
