# Review Deliverables

Proof audits, Reviewer #2 reviews and QC audits end with two files built from **one shared findings list**: an Excel workbook (`.xlsx`) to track the findings and a Word report (`.docx`) to read and send. Finish the review and assign IDs first, then build both files from that same list so they can never disagree. Skip the files only if the user asks for the review in chat only. The pre-submission audit has its own PDF deliverable (`mode-presubmission-audit.md`, Stage 6) and uses the workbook only when the user wants to track fixes.

## 1. IDs, severities and verdicts

| Mode (`review.mode`) | IDs | Severities | Recommendation or verdict |
|---|---|---|---|
| `reviewer2` | `M1, M2, …` major; `m1, m2, …` minor | Major, Minor | Accept / Minor revision / Major revision / Reject |
| `proof-audit` | `P1, P2, …` | Error, Gap, Presentation | Sound / Sound with gaps / Contains errors |
| `qc-audit` | `Q1, …` (Modules A–C); `P1, …` (Module D) | Critical, Major, Minor; Error, Gap, Presentation | Clean / Minor fixes only / Major fixes needed / Results affected (computed from severities) |
| `presubmission` | `B1, …` blocking; `E1, …` editorial | Major (blocking), Minor (editorial) | `Readiness N/10` |

A finding keeps the same ID in both files and in any later response letter.

## 2. Fields per finding

`id`, `severity`, `category`, `location`, `finding`, `why` (why it matters), `fix` (suggested fix); optional `module` (QC audit: A, B, C or D).

**Category** (one per finding): Notation; Estimand & Assumptions; Methodology; Theory & Proofs; Simulation (ADEMP); Baselines; Real-Data Application; Uncertainty Quantification; Consistency (Main–Supplement); Numerical Accuracy; Journal Structure; LaTeX & Presentation; Reproducibility; Writing & Clarity.

**Location must be specific:** section, page (say printed or PDF), equation, theorem, table, figure or line. If an issue recurs, give at least one concrete location and say it recurs.

## 3. The findings file

Write the list to `findings.json` in the format of `templates/findings-example.json`:

```json
{
  "manuscript": {"title": "…", "short_title": "…", "scope": "Sections 3–5 and Appendix B", "files": "main.pdf (32 pp.); supplement.pdf (41 pp.)"},
  "review": {"mode": "reviewer2", "date": "YYYY-MM-DD", "recommendation": "Major revision",
             "summary": "…", "assessment": "…", "methods_note": "…"},
  "findings":  [{"id": "M1", "severity": "Major", "category": "Baselines", "location": "Section 6, Table 3",
                 "finding": "…", "why": "…", "fix": "…"}],
  "checklist": [{"item": "LaTeX hygiene", "result": "Pass", "ids": [], "comment": "…"}],
  "verified":  ["All 64 shared cells of Table 1 and Table S6 agree."],
  "priority":  ["M1 — …", "M3 — …"]
}
```

`verified` is required for `proof-audit` and `qc-audit` (the script warns when it is empty) and optional for `reviewer2`. `priority` is optional.

Then build:

```bash
python3 scripts/build_review_files.py findings.json --outdir .
```

The script writes `<short-title>_review_<YYYY-MM-DD>.xlsx` and `.docx`, stops with an error on duplicate or malformed IDs, severities that do not belong to the mode, empty locations, or a recommendation that does not fit the mode (for a QC audit, one that does not match the computed verdict), and prints the counts by severity.

## 4. Workbook layout

1. **Findings:** one row per finding, columns ID | Severity | Category | Location | Finding | Why it matters | Suggested fix | Status | Author response | Notes. Status defaults to `Open` with a dropdown of `Open` / `Addressed` / `Disputed` / `Won't fix`; Author response and Notes are left blank for the authors. Header row frozen, autofilter on, text wrapped, readable column widths.
2. **Summary:** title, review date, mode, scope, files, recommendation or verdict; a Severity × Category count table and a count by Status, all computed with `COUNTIFS` formulas on the Findings sheet (never typed numbers), so the counts update as the authors work through the list.
3. **Checklist:** Item | Result (`Pass` / `Partial` / `Fail` / `N/A`) | Linked finding IDs | Comment. For Reviewer #2 and proof audits, use the items in `checklists.md` Sections 1–2; for QC audits, one row per pass run.
4. **Verified:** one row per check that passed.

The workbook asks the spreadsheet application to recalculate on open, so the counts display in Excel, LibreOffice and Google Sheets.

## 5. Word report layout

1. **Title block:** "Referee Report" (Reviewer #2), "Proof & Derivation Audit", "Quality-Control Audit" or "Pre-Submission Audit"; manuscript title; date; scope; files.
2. **Summary of the submission:** one paragraph in the reviewer's own words.
3. **Overall assessment and recommendation:** must match the Summary sheet. QC audits add a count box (counts by severity and the number of verified checks).
4. **Findings:** Reviewer #2: Major comments, then Minor comments. Proof audit: Error → Gap → Presentation, in manuscript order within each group. QC audit: one lettered section per module (A Consistency, B Numerical, C Structure, D Proofs). Each finding is headed by its ID and location, then the problem, why it matters, and the suggested fix.
5. **Verified as correct.**
6. **Checklist results:** a short table of item, result, linked IDs.
7. **Priority for revision** (when given).
8. **Methods note** (when given).
9. **Closing line:** "Finding IDs correspond to the accompanying workbook `<filename>.xlsx`."

Formatting: 11 pt body text, numbered headings. Math reads cleanly in Word: Unicode symbols for short expressions (θ̂, Σ, ≤, →, 𝔼) and any longer expression as LaTeX in a monospace font. Never leave raw `$…$` delimiters in the prose (the script warns if it finds them).

If a `docx` or `xlsx` skill is available in the session, its conventions may be followed for any extra formatting, but the structure above stays the same.

## 6. Before delivering

* Run `python3 scripts/build_review_files.py findings.json --outdir . --verify`. With LibreOffice installed, `--verify` recalculates the workbook headlessly and confirms that the formula counts equal the number of findings; in all cases it reopens both files and checks that the ID sets are identical, the recommendation is the same in both, and no Location cell is empty.
* Run the delivery checks in `checklists.md`, Section 7.
* Send both files. In chat, give only the recommendation or verdict, the counts by severity, and the top three issues by ID. Do not repeat the full review in chat.
