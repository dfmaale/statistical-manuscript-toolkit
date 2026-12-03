---
name: statistical-manuscript-toolkit
description: Use when designing, drafting, reviewing, QC-auditing or writing rebuttals for a statistics, biostatistics or statistical ML manuscript (JMLR, Statistics in Medicine, Biometrics, JASA).
license: MIT
---

# Statistical Manuscript Toolkit

One framework for the whole life of a statistical methodology paper: **design → draft → self-review → quality control → pre-submission audit → response to reviewers**. It covers JMLR and general statistics and biostatistics journals (Statistics in Medicine, Biometrics, JASA, Biostatistics, JRSS-B and similar).

The pipeline every paper follows:

Estimand → Identifiability → Construction → Theory → Inference → Validation → Sensitivity → Application → Failure analysis

---

## 1. Start here: journal profile, house rules, mode

**Journal profile.** Load one before writing or auditing anything journal-specific.
* **JMLR** (the user names JMLR, `jmlr2e`, or MLOSS) → `references/journal-jmlr.md`.
* **Any other statistics or biostatistics journal** → `references/journal-general.md`.
* If the target is unknown and it changes the output (a new draft, a pre-submission audit), ask once. Otherwise use the general profile.

**House rules.** Always apply `references/house-rules.md`. It holds the author's (or supervisor's) standing style rules and overrides generic defaults. When it conflicts with a journal requirement, flag the conflict once instead of switching silently.

**Mode.** Infer it from the request. If the request clearly fits none, ask which mode before writing. Modes can be chained (for example, a QC audit followed by a rebuttal).

| Mode | Typical request | Load | Deliverable |
|---|---|---|---|
| Design | "plan the paper", "what theorems do I need" | `manuscript-blueprint.md`, `simulation-and-validation.md` | Estimand, numbered assumptions, theorem list, Theory-to-Experiment table |
| Draft | "draft this", "turn these notes into LaTeX" | `manuscript-blueprint.md`, `principles-and-notation.md`, journal profile | Compilable LaTeX |
| Proof & derivation audit | "check this proof / derivation" | `mode-proof-audit.md`, `verification-rules.md`, `deliverables.md` | `.xlsx` + `.docx` |
| Reviewer #2 | "review this section", "be Reviewer 2" | `mode-reviewer2.md`, `verification-rules.md`, `deliverables.md` | `.xlsx` + `.docx` |
| QC audit | "QC", "check consistency", "check the numbers", "verify the supplement" | `mode-qc-audit.md`, `verification-rules.md`, `deliverables.md` | `.xlsx` + `.docx` |
| Pre-submission audit | "audit before submission", "is it ready to submit" | `mode-presubmission-audit.md`, `checklists.md`, `verification-rules.md`, journal profile | PDF report + compile-tested patched `.tex` |
| Rebuttal | "help me respond to the reviewers" | Section 4 below | Point-by-point response letter |

All reference files are in `references/`; templates in `templates/`; helper scripts in `scripts/`.

---

## 2. Rules for every mode

1. **Never invent** results, numbers, proofs, citations or BibTeX keys. Insert `[RESULT NEEDED]`, `[PROOF NEEDED]` or `[CITATION NEEDED]` instead, and never fill a template table with plausible-looking numbers.
2. **Estimand first.** Define the target estimand (or region) as a population quantity before any estimator, algorithm or loss function.
3. **Calibrate claims.** Write "efficient", "optimal", "minimax", "doubly robust" or "exact finite-sample" only when a theorem in the paper proves it. No hype words ("novel", "powerful", "state-of-the-art", "groundbreaking").
4. **Pair every point estimate with its uncertainty** (interval, standard error, or coverage with its Monte Carlo standard error).
5. **Keep notation uniform** across text, algorithms, tables and proofs (`references/principles-and-notation.md`).
6. **Verify before asserting** (all review and audit modes). Render the page before calling an equation wrong; search both files before claiming something is absent; recompute a number before calling it wrong; rule out "different experiment" explanations; simulate a disputed step on a tiny instance. Report what was checked and found correct, not only what is wrong. Full rules: `references/verification-rules.md`.
7. **Confidentiality.** A manuscript under review stays local: never upload its text to outside services or search the web for it.

---

## 3. Drafting and design

**Design mode.** Before any prose, fix: the estimand (Section 4 of the blueprint), the numbered identifying assumptions, the list of theorems with what each proves, and the Theory-to-Experiment Mapping table (every theorem tested by at least one experiment, every experiment tied to at least one claim). Use `references/manuscript-blueprint.md` and `references/simulation-and-validation.md`.

**Drafting mode.**
* **New JMLR manuscript:** write `templates/jmlr-main.tex` verbatim to `main.tex` (next to the official `jmlr2e.sty` and `references.bib`) and fill it section by section.
* **Existing manuscript or another journal:** revise one section at a time against the blueprint, the notation conventions and the house rules.
* Output a compilable LaTeX fragment (no preamble unless asked).
* Flag every symbol used before it is defined and every claim that needs a citation, instead of inventing references.
* Before handing back any LaTeX, run the LaTeX hygiene items in `references/checklists.md` and, when a full `.tex` file exists, `python3 scripts/latex_scan.py main.tex` (add `--journal jmlr` for JMLR).

---

## 4. Rebuttal / response letter

Draft diplomatic, point-by-point responses backed by actual manuscript revisions.
* For each comment give: the reviewer's point (quoted or faithfully summarized), the response, and the change made with its location (section, page, equation, table).
* Never describe a revision as made unless it has been made; mark pending changes **[TO DO]**.
* When a reviewer is wrong, say so politely and show the evidence (an equation, a table, a recomputed number), applying the verification rules.
* When the review arrived as a findings workbook from this skill, reuse its IDs and fill its *Author response* and *Status* columns.

---

## 5. Review and audit modes: common workflow

1. **Set up.** Extract the text with page markers (`python3 scripts/qc_checks.py extract main.pdf`, same for the supplement), record the offset between printed and PDF page numbers, and list the theorems, lemmas, assumptions, tables and figures in each file.
2. **Plan.** Create a task list with one item per stage or module of the chosen mode, plus a final item "verify and build the files".
3. **Review.** Follow the mode file. Record each finding once, with a specific location, at the moment it is verified.
4. **Build the deliverables from one findings list.** Write the findings to a JSON file in the format of `templates/findings-example.json`, then run `python3 scripts/build_review_files.py findings.json --outdir .` to produce the workbook and the Word report together, so they can never disagree. Details and the delivery checks are in `references/deliverables.md`.
5. **Reply briefly.** In chat give only the recommendation or verdict, the counts by severity, and the top three issues by ID. The files carry the rest.

Skip the files only when the user asks for the review in chat only.

---

## 6. Files in this skill

| File | Contents |
|---|---|
| `references/principles-and-notation.md` | Writing tone, estimand-first organization, typography and inference notation |
| `references/manuscript-blueprint.md` | 12-section methodology blueprint, track weights, compact flow for shorter journals |
| `references/simulation-and-validation.md` | ADEMP, six-regime stress tests, Monte Carlo error, sensitivity analysis, real-data application, reproducibility |
| `references/checklists.md` | LaTeX hygiene, reproducibility, efficiency, Theory-to-Experiment, stress tests, reviewer gate, delivery checks |
| `references/verification-rules.md` | Quality-control rules that apply to every review and audit |
| `references/mode-proof-audit.md` | Proof & derivation audit procedure and its 14 checks |
| `references/mode-reviewer2.md` | Reviewer #2 simulation |
| `references/mode-qc-audit.md` | Main/supplement consistency passes, numerical cross-checks, journal-structure checks |
| `references/mode-presubmission-audit.md` | Stages 0–6 pre-submission audit with PDF report and patched manuscript |
| `references/deliverables.md` | Findings IDs and fields, workbook and Word report layout, delivery checks |
| `references/journal-jmlr.md` | `jmlr2e` setup and JMLR formatting compliance |
| `references/journal-general.md` | Notes for Statistics in Medicine, Biometrics, JASA (T&M and ACS) and similar journals |
| `references/house-rules.md` | The author's house style (edit to customize) |
| `templates/jmlr-main.tex` | Compile-tested JMLR manuscript template |
| `templates/audit-report.tex` | Compile-tested PDF template for the pre-submission audit |
| `templates/findings-example.json` | Example findings file for `build_review_files.py` |
| `scripts/latex_scan.py` | Scripted LaTeX scans (stacked headings, unreferenced equations, missing citations, placeholders, journal rules) |
| `scripts/qc_checks.py` | PDF text extraction with page markers, cross-reference resolver, SE-versus-rate check, convergence-rate check |
| `scripts/build_review_files.py` | Builds and cross-checks the `.xlsx` workbook and `.docx` report from one findings JSON |

Scripts need Python 3 with `openpyxl` and `python-docx`; PDF work needs `poppler-utils` (`pdftotext`, `pdftoppm`); LaTeX work needs `pdflatex`. Install what is missing (`pip install openpyxl python-docx`).

---

## Maintenance note

When editing this file, never put a dollar sign immediately before a digit; write `${1-\alpha}$` or plain text instead. Skill arguments are substituted for a dollar sign followed by a digit, which corrupts the math whenever the skill is invoked with arguments.
