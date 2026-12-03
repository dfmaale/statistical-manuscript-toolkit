#!/usr/bin/env python3
"""Build the review workbook (.xlsx) and Word report (.docx) from one findings file.

Usage:
    python3 build_review_files.py findings.json [--outdir DIR] [--verify]

Both files are built from the same list, so they cannot disagree. The script
validates the findings first (IDs, severities, categories, locations,
recommendation) and stops with a list of problems if any check fails.

--verify reopens both files and checks that the ID sets, recommendation and
locations agree. When LibreOffice (soffice) is installed it also recalculates
the workbook headlessly and confirms the COUNTIFS totals equal the findings.

Requires: openpyxl, python-docx  (pip install openpyxl python-docx)
"""
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor
except ImportError as exc:  # pragma: no cover
    sys.exit(f"Missing dependency ({exc.name}). Install with: pip install openpyxl python-docx")

CATEGORIES = [
    "Notation", "Estimand & Assumptions", "Methodology", "Theory & Proofs", "Simulation (ADEMP)",
    "Baselines", "Real-Data Application", "Uncertainty Quantification", "Consistency (Main–Supplement)",
    "Numerical Accuracy", "Journal Structure", "LaTeX & Presentation", "Reproducibility", "Writing & Clarity",
]
STATUSES = ["Open", "Addressed", "Disputed", "Won't fix"]
RESULTS = ["Pass", "Partial", "Fail", "N/A"]
PROOF_SEV = ["Error", "Gap", "Presentation"]

MODES = {
    "reviewer2": {
        "title": "Referee Report",
        "ids": {r"M\d+": ["Major"], r"m\d+": ["Minor"]},
        "severities": ["Major", "Minor"],
        "recommendations": ["Accept", "Minor revision", "Major revision", "Reject"],
    },
    "proof-audit": {
        "title": "Proof & Derivation Audit",
        "ids": {r"P\d+": PROOF_SEV},
        "severities": PROOF_SEV,
        "recommendations": ["Sound", "Sound with gaps", "Contains errors"],
    },
    "qc-audit": {
        "title": "Quality-Control Audit",
        "ids": {r"Q\d+": ["Critical", "Major", "Minor"], r"P\d+": PROOF_SEV},
        "severities": ["Critical", "Major", "Minor"] + PROOF_SEV,
        "recommendations": ["Clean", "Minor fixes only", "Major fixes needed", "Results affected"],
    },
    "presubmission": {
        "title": "Pre-Submission Audit",
        "ids": {r"B\d+": ["Major"], r"E\d+": ["Minor"]},
        "severities": ["Major", "Minor"],
        "recommendations": None,  # "Readiness N/10"
    },
}
MODULES = {"A": "A. Main text and supplement consistency", "B": "B. Numbers and claims",
           "C": "C. Journal-structure checks", "D": "D. Proofs"}
HEADERS = ["ID", "Severity", "Category", "Location", "Finding", "Why it matters", "Suggested fix",
           "Status", "Author response", "Notes"]
WIDTHS = [7, 12, 22, 26, 60, 45, 50, 12, 40, 30]
HEAD_FILL = PatternFill("solid", fgColor="1F3A60")
HEAD_FONT = Font(bold=True, color="FFFFFF")


# ------------------------------------------------------------- validation ---
def id_key(fid):
    m = re.match(r"([A-Za-z]+)(\d+)$", fid)
    return (m.group(1), int(m.group(2))) if m else (fid, 0)


def qc_verdict(findings):
    sev = {f["severity"] for f in findings}
    if sev & {"Critical", "Error"}:
        return "Results affected"
    if sev & {"Major", "Gap"}:
        return "Major fixes needed"
    return "Minor fixes only" if findings else "Clean"


def validate(data):
    errors, warnings = [], []
    review = data.get("review", {})
    mode = review.get("mode")
    if mode not in MODES:
        return [f"review.mode must be one of {list(MODES)}; got {mode!r}"], warnings
    spec = MODES[mode]
    findings = data.get("findings", [])
    if not data.get("manuscript", {}).get("title"):
        errors.append("manuscript.title is missing")
    seen = Counter(f.get("id") for f in findings)
    for fid, n in seen.items():
        if n > 1:
            errors.append(f"duplicate ID {fid}")
    for f in findings:
        fid = f.get("id", "?")
        for field in ("id", "severity", "category", "location", "finding", "why", "fix"):
            if not str(f.get(field, "")).strip():
                errors.append(f"{fid}: field '{field}' is empty")
        allowed = next((sev for pat, sev in spec["ids"].items() if re.fullmatch(pat, fid)), None)
        if allowed is None:
            errors.append(f"{fid}: ID does not fit mode {mode} (expected {', '.join(spec['ids'])})")
        elif f.get("severity") not in allowed:
            errors.append(f"{fid}: severity {f.get('severity')!r} not allowed for this ID (use {allowed})")
        if f.get("category") not in CATEGORIES:
            errors.append(f"{fid}: category {f.get('category')!r} not in the category list")
        if mode == "qc-audit" and fid.startswith("Q") and f.get("module") not in ("A", "B", "C"):
            errors.append(f"{fid}: QC findings need module A, B or C")
        for field in ("finding", "why", "fix"):
            if re.search(r"\$[^$]+\$", str(f.get(field, ""))):
                warnings.append(f"{fid}: raw $...$ math in '{field}'; use Unicode or `LaTeX in backticks`")
    rec = review.get("recommendation", "")
    if mode == "qc-audit":
        want = qc_verdict(findings)
        if rec != want:
            errors.append(f"recommendation {rec!r} does not match the computed QC verdict {want!r}")
    elif mode == "presubmission":
        if not re.fullmatch(r"Readiness ([1-9]|10)/10", rec):
            errors.append("presubmission recommendation must read 'Readiness N/10'")
    elif rec not in spec["recommendations"]:
        errors.append(f"recommendation {rec!r} must be one of {spec['recommendations']}")
    if mode == "proof-audit":
        want = "Contains errors" if any(f["severity"] == "Error" for f in findings) else (
            "Sound with gaps" if any(f["severity"] == "Gap" for f in findings) else "Sound")
        if rec != want and not errors:
            warnings.append(f"proof-audit verdict is {rec!r} but the severities suggest {want!r}")
    ids = set(seen)
    for row in data.get("checklist", []):
        if row.get("result") not in RESULTS:
            errors.append(f"checklist item {row.get('item')!r}: result must be one of {RESULTS}")
        for i in row.get("ids", []):
            if i not in ids:
                errors.append(f"checklist item {row.get('item')!r} links unknown ID {i}")
    if mode in ("proof-audit", "qc-audit") and not data.get("verified"):
        warnings.append("no 'verified' entries: audits should record what was checked and found correct")
    return errors, warnings


def ordered(findings, mode):
    if mode == "reviewer2":
        return sorted(findings, key=lambda f: (f["id"][0] != "M", id_key(f["id"])[1]))
    if mode == "proof-audit":
        return sorted(findings, key=lambda f: PROOF_SEV.index(f["severity"]))  # stable: manuscript order kept
    if mode == "presubmission":
        return sorted(findings, key=lambda f: (f["id"][0] != "B", id_key(f["id"])[1]))
    return sorted(findings, key=lambda f: (f.get("module") or "D", id_key(f["id"])[0] != "Q", id_key(f["id"])[1]))


# --------------------------------------------------------------- workbook ---
def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
        cell.alignment = Alignment(vertical="center", wrap_text=True)


def build_xlsx(data, path):
    mode = data["review"]["mode"]
    spec = MODES[mode]
    findings = ordered(data["findings"], mode)
    wb = Workbook()

    ws = wb.active
    ws.title = "Findings"
    ws.append(HEADERS)
    style_header(ws, 1, len(HEADERS))
    for f in findings:
        ws.append([f["id"], f["severity"], f["category"], f["location"], f["finding"], f["why"], f["fix"],
                   f.get("status", "Open"), f.get("author_response", ""), f.get("notes", "")])
    last = max(ws.max_row, 2)
    for i, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{last}"
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=False)
    dv.error, dv.errorTitle = "Choose Open, Addressed, Disputed or Won't fix.", "Status"
    ws.add_data_validation(dv)
    dv.add("H2:H1000")

    sm = wb.create_sheet("Summary")
    meta = data["manuscript"]
    rows = [("Manuscript", meta["title"]), ("Review date", data["review"]["date"]),
            ("Mode", spec["title"]), ("Scope", meta.get("scope", "")), ("Files", meta.get("files", "")),
            ("Recommendation / verdict", data["review"]["recommendation"]),
            ("Total findings", "=COUNTA(Findings!$A$2:$A$1000)")]
    for r, (k, v) in enumerate(rows, 1):
        sm.cell(row=r, column=1, value=k).font = Font(bold=True)
        sm.cell(row=r, column=2, value=v).alignment = Alignment(wrap_text=True, vertical="top")
    start = len(rows) + 2
    sevs = spec["severities"]
    sm.cell(row=start, column=1, value="Category")
    for j, s in enumerate(sevs, 2):
        sm.cell(row=start, column=j, value=s)
    sm.cell(row=start, column=len(sevs) + 2, value="Total")
    style_header(sm, start, len(sevs) + 2)
    for i, cat in enumerate(CATEGORIES, start + 1):
        sm.cell(row=i, column=1, value=cat)
        for j in range(2, len(sevs) + 2):
            col = get_column_letter(j)
            sm.cell(row=i, column=j, value=f'=COUNTIFS(Findings!$B$2:$B$1000,{col}${start},Findings!$C$2:$C$1000,$A{i})')
        sm.cell(row=i, column=len(sevs) + 2,
                value=f"=SUM({get_column_letter(2)}{i}:{get_column_letter(len(sevs) + 1)}{i})")
    tot = start + len(CATEGORIES) + 1
    sm.cell(row=tot, column=1, value="Total").font = Font(bold=True)
    for j in range(2, len(sevs) + 3):
        col = get_column_letter(j)
        sm.cell(row=tot, column=j, value=f"=SUM({col}{start + 1}:{col}{tot - 1})").font = Font(bold=True)
    st = tot + 2
    sm.cell(row=st, column=1, value="Status")
    sm.cell(row=st, column=2, value="Count")
    style_header(sm, st, 2)
    for i, s in enumerate(STATUSES, st + 1):
        sm.cell(row=i, column=1, value=s)
        sm.cell(row=i, column=2, value=f'=COUNTIF(Findings!$H$2:$H$1000,"{s}")')
    sm.column_dimensions["A"].width = 32
    sm.column_dimensions["B"].width = 60
    for j in range(3, len(sevs) + 3):
        sm.column_dimensions[get_column_letter(j)].width = 13

    ck = wb.create_sheet("Checklist")
    ck.append(["Item", "Result", "Linked finding IDs", "Comment"])
    style_header(ck, 1, 4)
    for row in data.get("checklist", []):
        ck.append([row["item"], row["result"], ", ".join(row.get("ids", [])), row.get("comment", "")])
    dv2 = DataValidation(type="list", formula1='"' + ",".join(RESULTS) + '"')
    ck.add_data_validation(dv2)
    dv2.add("B2:B500")
    for col, w in zip("ABCD", (48, 10, 20, 70)):
        ck.column_dimensions[col].width = w
    for row in ck.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ck.freeze_panes = "A2"

    vf = wb.create_sheet("Verified")
    vf.append(["Verified as correct"])
    style_header(vf, 1, 1)
    for v in data.get("verified", []):
        vf.append([v])
    vf.column_dimensions["A"].width = 120
    for row in vf.iter_rows(min_row=2):
        row[0].alignment = Alignment(wrap_text=True, vertical="top")

    wb.calculation.fullCalcOnLoad = True
    wb.save(path)


# ----------------------------------------------------------------- report ---
def add_rich(par, text, size=None):
    """Add text to a paragraph, rendering `backticked` segments in a monospace font."""
    for k, seg in enumerate(re.split(r"`([^`]*)`", str(text))):
        if not seg:
            continue
        run = par.add_run(seg)
        if k % 2:
            run.font.name = "Courier New"
        if size:
            run.font.size = size
    return par


def labelled(doc, label, text):
    p = doc.add_paragraph()
    p.add_run(label + " ").bold = True
    add_rich(p, text)
    return p


def table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for c, h in zip(t.rows[0].cells, header):
        c.text = ""
        c.paragraphs[0].add_run(str(h)).bold = True
    for r in rows:
        cells = t.add_row().cells
        for c, v in zip(cells, r):
            c.text = ""
            add_rich(c.paragraphs[0], v, Pt(10))
    return t


def build_docx(data, path, xlsx_name):
    mode = data["review"]["mode"]
    spec = MODES[mode]
    meta, review = data["manuscript"], data["review"]
    findings = ordered(data["findings"], mode)
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(11)

    doc.add_heading(spec["title"], 0)
    p = doc.add_paragraph()
    p.add_run(meta["title"]).italic = True
    for k, v in (("Date", review["date"]), ("Scope", meta.get("scope")), ("Files", meta.get("files"))):
        if v:
            labelled(doc, k + ":", v)

    n = 1
    if review.get("summary"):
        doc.add_heading(f"{n}. Summary of the submission", 1); n += 1
        add_rich(doc.add_paragraph(), review["summary"])
    doc.add_heading(f"{n}. Overall assessment and recommendation", 1); n += 1
    labelled(doc, "Recommendation:" if mode == "reviewer2" else "Verdict:", review["recommendation"])
    if review.get("assessment"):
        add_rich(doc.add_paragraph(), review["assessment"])
    counts = Counter(f["severity"] for f in findings)
    box = [(s, counts.get(s, 0)) for s in spec["severities"]]
    if mode in ("qc-audit", "proof-audit"):
        box.append(("Verified checks", len(data.get("verified", []))))
    table(doc, [k for k, _ in box], [[str(v) for _, v in box]])

    doc.add_heading(f"{n}. Findings", 1); n += 1

    def finding_block(f):
        doc.add_heading(f"{f['id']} — {f['location']}", 3)
        labelled(doc, "Severity and category:", f"{f['severity']}; {f['category']}")
        labelled(doc, "Problem.", f["finding"])
        labelled(doc, "Why it matters.", f["why"])
        labelled(doc, "Suggested fix.", f["fix"])
        tab = f.get("table")
        if tab and tab.get("columns"):
            table(doc, tab["columns"], tab.get("rows", []))
            doc.add_paragraph()

    if mode == "reviewer2":
        groups = [("Major comments", [f for f in findings if f["severity"] == "Major"]),
                  ("Minor comments", [f for f in findings if f["severity"] == "Minor"])]
    elif mode == "proof-audit":
        groups = [(s, [f for f in findings if f["severity"] == s]) for s in PROOF_SEV]
    elif mode == "presubmission":
        groups = [("Blocking issues", [f for f in findings if f["id"].startswith("B")]),
                  ("Minor and editorial improvements", [f for f in findings if f["id"].startswith("E")])]
    else:
        groups = [(MODULES[m], [f for f in findings if (f.get("module") or "D") == m]) for m in "ABCD"]
    for name, items in groups:
        if not items:
            continue
        doc.add_heading(name, 2)
        for f in items:
            finding_block(f)
    if not findings:
        doc.add_paragraph("No findings.")

    if data.get("verified"):
        doc.add_heading(f"{n}. Verified as correct", 1); n += 1
        for v in data["verified"]:
            add_rich(doc.add_paragraph(style="List Bullet"), v)
    if data.get("checklist"):
        doc.add_heading(f"{n}. Checklist results", 1); n += 1
        table(doc, ["Item", "Result", "Linked IDs"],
              [[r["item"], r["result"], ", ".join(r.get("ids", [])) or "—"] for r in data["checklist"]])
    if data.get("priority"):
        doc.add_heading(f"{n}. Priority for revision", 1); n += 1
        for v in data["priority"]:
            add_rich(doc.add_paragraph(style="List Number"), v)
    if review.get("methods_note"):
        doc.add_heading(f"{n}. Methods note", 1); n += 1
        add_rich(doc.add_paragraph(), review["methods_note"])

    doc.add_paragraph()
    end = doc.add_paragraph()
    add_rich(end, f"Finding IDs correspond to the accompanying workbook `{xlsx_name}`.")
    end.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in end.runs:
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    doc.save(path)


# ----------------------------------------------------------------- verify ---
def verify(data, xlsx, docx_path):
    problems = []
    want_ids = {f["id"] for f in data["findings"]}
    wb = load_workbook(xlsx)
    ws = wb["Findings"]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    x_ids = {r[0] for r in rows if r[0]}
    if x_ids != want_ids:
        problems.append(f"workbook IDs differ: {sorted(x_ids ^ want_ids)}")
    if any(r[0] and not (r[3] or "").strip() for r in rows):
        problems.append("a Location cell is empty in the workbook")
    rec_x = wb["Summary"]["B6"].value
    doc = Document(docx_path)
    paras = [p.text for p in doc.paragraphs]
    d_ids = {m.group(1) for t in paras for m in [re.match(r"([A-Za-z]+\d+) — ", t)] if m}
    if d_ids != want_ids:
        problems.append(f"report IDs differ: {sorted(d_ids ^ want_ids)}")
    rec = data["review"]["recommendation"]
    if rec_x != rec or not any(t.endswith(": " + rec) for t in paras):
        problems.append(f"recommendation differs between files (workbook: {rec_x!r}, expected {rec!r})")

    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", tmp, str(xlsx)],
                           capture_output=True, timeout=180)
            out = Path(tmp) / Path(xlsx).name
            if out.exists():
                sm = load_workbook(out, data_only=True)["Summary"]
                total = sm["B7"].value
                grand, last_col = None, len(MODES[data["review"]["mode"]]["severities"]) + 2
                for r in range(8, sm.max_row + 1):
                    if sm.cell(row=r, column=1).value == "Total":
                        grand = sm.cell(row=r, column=last_col).value
                        break
                n = len(data["findings"])
                if total != n or grand != n:
                    problems.append(f"recalculated totals ({total}, {grand}) differ from the {n} findings")
                else:
                    print(f"LibreOffice recalculation: totals = {n}, matching the findings")
            else:
                print("LibreOffice recalculation skipped (conversion failed)")
    else:
        print("LibreOffice not found: formula totals not recalculated (they will compute when opened)")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("findings", type=Path)
    ap.add_argument("--outdir", type=Path, default=Path("."))
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    data = json.loads(args.findings.read_text())
    data.setdefault("review", {}).setdefault("date", dt.date.today().isoformat())
    errors, warnings = validate(data)
    for w in warnings:
        print("warning:", w)
    if errors:
        print("Cannot build the files:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    short = re.sub(r"[^A-Za-z0-9_-]+", "-", data["manuscript"].get("short_title") or "manuscript").strip("-")
    stem = f"{short}_review_{data['review']['date']}"
    args.outdir.mkdir(parents=True, exist_ok=True)
    xlsx, docx_path = args.outdir / f"{stem}.xlsx", args.outdir / f"{stem}.docx"
    build_xlsx(data, xlsx)
    build_docx(data, docx_path, xlsx.name)
    counts = Counter(f["severity"] for f in data["findings"])
    print(f"wrote {xlsx}\nwrote {docx_path}")
    print(f"{MODES[data['review']['mode']]['title']}: {data['review']['recommendation']}; "
          + ", ".join(f"{s} {counts.get(s, 0)}" for s in MODES[data['review']['mode']]["severities"])
          + f"; verified {len(data.get('verified', []))}")
    if args.verify:
        problems = verify(data, xlsx, docx_path)
        if problems:
            print("Verification FAILED:")
            for p in problems:
                print("  -", p)
            sys.exit(2)
        print("Verification passed: IDs, recommendation and locations agree in both files.")


if __name__ == "__main__":
    main()
