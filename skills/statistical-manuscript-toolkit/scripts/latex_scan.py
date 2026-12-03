#!/usr/bin/env python3
"""Scripted LaTeX scans for a statistics manuscript.

Usage:
    python3 latex_scan.py main.tex [--journal general|jmlr]

Follows \\input and \\include files, then reports every hit as file:line so it
can be confirmed by reading it. Nothing is changed. Hits are candidates, not
verdicts: read each one before reporting it.
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

HYPE = r"\b(novel|state[- ]of[- ]the[- ]art|groundbreaking|ground-breaking|powerful|revolutionary|cutting[- ]edge|unprecedented)\b"
ROADMAP = r"^(this (sub)?section|in this (sub)?section|the (rest|remainder) of this|we now (turn|describe|present)|this (chapter|appendix) )"
PLACEHOLDERS = r"\[(CITATION NEEDED|RESULT NEEDED|PROOF NEEDED|TO DO)\]"
HEADING = r"\\(part|chapter|(sub)*section|paragraph)\*?\s*[\[{]"
MATH_ENVS = {"equation", "align", "gather", "multline", "flalign", "eqnarray", "alignat"}


def strip_comment(line):
    """Remove a LaTeX comment (an unescaped %) from a line."""
    return re.sub(r"(?<!\\)%.*$", "", line)


def load(path, seen=None):
    """Return a list of (file, line_no, raw_line), following \\input/\\include."""
    seen = seen if seen is not None else set()
    path = path.resolve()
    if path in seen or not path.exists():
        return []
    seen.add(path)
    out = []
    for i, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
        out.append((path, i, raw))
        for m in re.finditer(r"\\(?:input|include)\{([^}]+)\}", strip_comment(raw)):
            child = (path.parent / m.group(1))
            if child.suffix != ".tex":
                child = child.with_name(child.name + ".tex")
            out.extend(load(child, seen))
    return out


class Report:
    def __init__(self, root):
        self.root = root
        self.hits = defaultdict(list)

    def add(self, check, f, n, text):
        try:
            rel = f.relative_to(self.root)
        except ValueError:
            rel = f
        self.hits[check].append(f"{rel}:{n}: {text.strip()[:110]}")

    def note(self, check, text):
        self.hits[check].append(text)

    def show(self, order):
        total = 0
        clean = []
        for check in order:
            hits = self.hits.get(check, [])
            if not hits:
                clean.append(check)
                continue
            total += len(hits)
            print(f"\n## {check} ({len(hits)})")
            for h in hits[:60]:
                print("  " + h)
            if len(hits) > 60:
                print(f"  ... and {len(hits) - 60} more")
        if clean:
            print("\n## No hits")
            for check in clean:
                print("  " + check)
        print(f"\n{total} candidate hits. Read each one before reporting it.")


def scan(main, journal):
    lines = load(main)
    if not lines:
        sys.exit(f"Cannot read {main}")
    rep = Report(main.resolve().parent)
    text_all = "\n".join(strip_comment(r) for _, _, r in lines)

    # --- line-level scans -------------------------------------------------
    env_stack = []
    eq_labels = {}
    for idx, (f, n, raw) in enumerate(lines):
        line = strip_comment(raw)
        for m in re.finditer(r"\\(begin|end)\{([a-zA-Z*]+)\}", line):
            env = m.group(2).rstrip("*")
            if m.group(1) == "begin":
                env_stack.append(env)
            elif env in env_stack:
                env_stack.reverse(); env_stack.remove(env); env_stack.reverse()
        if any(e in MATH_ENVS for e in env_stack) or re.search(r"\\begin\{(%s)\}" % "|".join(MATH_ENVS), line):
            for lab in re.findall(r"\\label\{([^}]+)\}", line):
                eq_labels.setdefault(lab, (f, n))

        if re.search(PLACEHOLDERS, line):
            rep.add("Placeholders left in the text", f, n, line)
        if re.search(r"(\(--\)|&\s*--\s*(&|\\\\))", line):
            rep.add("Empty template table cells (--)", f, n, line)
        if re.search(HYPE, line, re.I):
            rep.add("Hype words", f, n, line)
        if "$$" in line:
            rep.add("Raw $$ display math (use equation or align)", f, n, line)
        if re.search(r"(?<!\\)(?<!operatorname\{)(?<!operatorname\*\{)\barg\s*\\?,?\s*(min|max)(?![a-zA-Z])", line) and "DeclareMathOperator" not in line:
            rep.add("arg min/max not set as an operator", f, n, line)
        if re.search(r"\^\{?T\}?(?![a-zA-Z])", line) and "$" in line:
            rep.add("Transpose written ^T (use \\top)", f, n, line)

        # heading checks: roadmap sentence or stacked heading after a heading
        if re.match(HEADING, line.strip()) and not line.strip().startswith("\\paragraph"):
            j = idx + 1
            while j < len(lines):
                nxt = strip_comment(lines[j][2]).strip()
                if nxt and not nxt.startswith("\\label"):
                    break
                j += 1
            if j < len(lines):
                nxt = strip_comment(lines[j][2]).strip()
                if re.match(r"\\((sub)*section|chapter)\*?\s*[\[{]|\\begin\{(table|figure)", nxt) or re.match(r"\\input\{fig", nxt):
                    rep.add("Heading stacked directly on another heading or a float", f, n, line)
                if re.match(ROADMAP, nxt, re.I):
                    rep.add("Roadmap sentence directly under a heading (house rule)", lines[j][0], lines[j][1], nxt)

        if journal == "jmlr":
            if re.search(r"\\paragraph\b|\\section\*|\\subsection\*|\\geometry|\\usepackage(\[[^]]*\])?\{geometry\}", line):
                rep.add("JMLR: unnumbered headings, \\paragraph or geometry", f, n, line)
            if re.search(r"floatsep|textfloatsep|intextsep|baselinestretch|linespread|bibsep|bibhang", line):
                rep.add("JMLR: spacing overrides", f, n, line)
            if re.search(r"\\begin\{(table|figure)\*?\}\[[^]]*[hH]", line):
                rep.add("JMLR: [h] floats (use t, b or p)", f, n, line)
            if "\\eqref" in line:
                rep.add("JMLR: \\eqref (write Equation~\\ref{...})", f, n, line)
            if re.search(r"\bdatasets?\b", line, re.I):
                rep.add("JMLR: 'dataset' (write 'data set')", f, n, line)
            if re.search(r"\\usepackage(\[[^]]*\])?\{[^}]*amsthm", line):
                rep.add("JMLR: amsthm loaded (jmlr2e defines the theorem environments)", f, n, line)
            if re.search(r"\\graphicspath\{\{(/|\.\./)", line) or re.search(r"\\input\{(/|\.\./)", line):
                rep.add("JMLR: paths outside the manuscript folder", f, n, line)
            if re.search(r"\s--\s", line) and "&" not in line:
                rep.add("JMLR: spaced dashes (write --- with no spaces)", f, n, line)

    # --- labels, references and citations ---------------------------------
    labels = set(re.findall(r"\\label\{([^}]+)\}", text_all))
    refs = set()
    for m in re.findall(r"\\(?:eq|auto|c|C|page|name)?ref\*?\{([^}]+)\}", text_all):
        refs.update(k.strip() for k in m.split(","))
    for lab, (f, n) in sorted(eq_labels.items(), key=lambda kv: (str(kv[1][0]), kv[1][1])):
        if lab not in refs:
            rep.add("Numbered equations never referenced", f, n, f"\\label{{{lab}}}")
    package_labels = {"LastPage"}  # created by packages, not by \\label
    for r in sorted(refs - labels - package_labels):
        rep.note("References to undefined labels", f"\\ref{{{r}}}")

    cited = set()
    for m in re.findall(r"\\(?:cite|citep|citet|citealp|citeauthor|citeyear|parencite|textcite)\*?(?:\[[^\]]*\])*\{([^}]*)\}", text_all):
        cited.update(k.strip() for k in m.split(",") if k.strip())
    bibkeys = set(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]*)\}", text_all))
    bibfiles = []
    for m in re.findall(r"\\(?:bibliography|addbibresource)\{([^}]+)\}", text_all):
        for name in m.split(","):
            p = main.resolve().parent / name.strip()
            if p.suffix != ".bib":
                p = p.with_name(p.name + ".bib")
            bibfiles.append(p)
    for p in bibfiles:
        if p.exists():
            bibkeys |= set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", p.read_text(errors="replace")))
        else:
            rep.note("Citations missing from the bibliography", f"bibliography file not found: {p.name}")
    if cited and not bibkeys and not bibfiles:
        rep.note("Citations missing from the bibliography", "no \\bibliography or \\bibitem found")
    for k in sorted(cited - bibkeys):
        if bibkeys:
            rep.note("Citations missing from the bibliography", k)

    # --- notation drift ----------------------------------------------------
    if re.search(r"\\phi\b", text_all) and re.search(r"\\varphi\b", text_all):
        rep.note("Notation drift", "both \\phi and \\varphi are used; check they denote different objects")
    hat_n = len(re.findall(r"\\hat\{\\theta\}_\{?n", text_all))
    hat_bare = len(re.findall(r"\\hat\{\\theta\}(?!_)", text_all))
    if hat_n and hat_bare:
        rep.note("Notation drift", f"\\hat{{\\theta}}_n used {hat_n} times and \\hat{{\\theta}} without _n {hat_bare} times")

    # --- JMLR document-level checks ------------------------------------------
    if journal == "jmlr":
        pos = {k: text_all.find(k) for k in ("\\acks", "\\appendix", "\\bibliography{")}
        present = {k: v for k, v in pos.items() if v >= 0}
        order = sorted(present, key=present.get)
        want = [k for k in ("\\acks", "\\appendix", "\\bibliography{") if k in present]
        if order != want:
            rep.note("JMLR: back-matter order (want \\acks, then \\appendix, then \\bibliography)", " < ".join(order))
        m = re.search(r"\\begin\{abstract\}(.?)", "\n".join(r for _, _, r in lines))
        if m and m.group(1) != "%":
            rep.note("JMLR: abstract", "\\begin{abstract} should be followed by % to prevent an extra indent")
        kw = re.search(r"\\begin\{keywords\}(.*?)\\end\{keywords\}", text_all, re.S)
        if kw:
            body = kw.group(1).strip()
            style = "semicolon-separated" if ";" in body else "comma-separated"
            rep.note("JMLR: keywords format (JMLR checklist: lowercase, comma-separated; check house rules)", f"{style}: {body[:90]}")

    order = [
        "Placeholders left in the text", "Empty template table cells (--)",
        "References to undefined labels", "Citations missing from the bibliography",
        "Numbered equations never referenced", "Heading stacked directly on another heading or a float",
        "Roadmap sentence directly under a heading (house rule)", "Hype words",
        "Raw $$ display math (use equation or align)", "arg min/max not set as an operator",
        "Transpose written ^T (use \\top)", "Notation drift",
    ]
    if journal == "jmlr":
        order += [
            "JMLR: unnumbered headings, \\paragraph or geometry", "JMLR: spacing overrides",
            "JMLR: [h] floats (use t, b or p)", "JMLR: \\eqref (write Equation~\\ref{...})",
            "JMLR: 'dataset' (write 'data set')", "JMLR: amsthm loaded (jmlr2e defines the theorem environments)",
            "JMLR: paths outside the manuscript folder", "JMLR: spaced dashes (write --- with no spaces)",
            "JMLR: back-matter order (want \\acks, then \\appendix, then \\bibliography)",
            "JMLR: abstract", "JMLR: keywords format (JMLR checklist: lowercase, comma-separated; check house rules)",
        ]
    files = sorted({str(f) for f, _, _ in lines})
    print(f"Scanned {len(files)} file(s), {len(lines)} lines; journal profile: {journal}")
    rep.show(order)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex", type=Path, help="main .tex file")
    ap.add_argument("--journal", choices=["general", "jmlr"], default="general")
    args = ap.parse_args()
    scan(args.tex, args.journal)


if __name__ == "__main__":
    main()
