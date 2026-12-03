# Statistical Manuscript Toolkit

A Claude skill for the whole life of a statistical methodology paper: **design → draft → self-review → quality control → pre-submission audit → response to reviewers**. It is built for statistics, biostatistics and statistical machine learning manuscripts aimed at journals such as the *Journal of Machine Learning Research*, *Statistics in Medicine*, *Biometrics* and *JASA*.

The skill encodes a fixed scientific pipeline:

> Estimand → Identifiability → Construction → Theory → Inference → Validation → Sensitivity → Application → Failure analysis

and a set of rules Claude follows in every mode: never invent results, numbers, proofs or citations (it leaves `[RESULT NEEDED]`, `[PROOF NEEDED]`, `[CITATION NEEDED]` instead); define the estimand before any estimator; claim efficiency, optimality or exact coverage only when a theorem proves it; and, in every review, verify before asserting.

## What it does

| Mode | Ask Claude… | You get |
|---|---|---|
| **Design** | "Plan the theory and simulations for this estimator." | Estimand, numbered assumptions, theorem list, Theory-to-Experiment mapping table |
| **Draft** | "Turn these notes into the identifiability section." | Compilable LaTeX that follows the blueprint, notation conventions and your house rules |
| **Proof & derivation audit** | "Check the proof of Theorem 2." | Findings classified Error / Gap / Presentation, as an Excel tracker and a Word report |
| **Reviewer #2** | "Review Section 5 as a harsh referee." | Major and minor comments with a recommendation, as an Excel tracker and a Word report |
| **QC audit** | "QC the main text against the supplement and check the numbers." | Verified consistency, numerical and proof defects, plus a list of what was checked and found correct |
| **Pre-submission audit** | "Audit main.tex before I submit to JMLR." | Readiness score, blocking issues with copy-pasteable LaTeX patches, a PDF report and a compile-tested patched manuscript |
| **Rebuttal** | "Help me respond to the reviewers." | Point-by-point response letter tied to actual revisions, with pending changes marked [TO DO] |

### Highlights

* **One findings list, two files.** Reviews are written once to a JSON findings list and turned into an `.xlsx` tracker (status dropdowns, live `COUNTIFS` summaries) and a `.docx` report by a script, so the two can never disagree.
* **Theory-mapped simulations.** ADEMP structure, six coverage stress-test regimes (correct, mild and severe misspecification, small *n*, high *d*, distribution shift) and Monte Carlo standard errors on every performance measure.
* **Quality-control layer.** Render the page before calling an equation wrong, search before claiming something is missing, recompute every disputed number, simulate disputed derivations, and report what was verified as correct.
* **Mechanical checks.** Scripts that scan LaTeX (stacked headings, unreferenced equations, missing citations, placeholders, JMLR formatting rules), resolve main/supplement cross-references, check `p (SE)` simulation tables for transposed digits, and fit convergence rates.
* **Journal profiles.** A full JMLR profile (official `jmlr2e` setup, formatting compliance, compile-tested templates) and a general profile for Statistics in Medicine, Biometrics, JASA (T&M and ACS) and similar venues.
* **House rules.** Your own (or your supervisor's) standing style rules live in one editable file and override generic defaults.

## Repository layout

```
.claude-plugin/                       Claude Code marketplace and plugin manifests
skills/statistical-manuscript-toolkit/
├── SKILL.md                          Entry point: modes, rules, workflow
├── references/                       Loaded only when a mode needs them
│   ├── principles-and-notation.md
│   ├── manuscript-blueprint.md
│   ├── simulation-and-validation.md
│   ├── checklists.md
│   ├── verification-rules.md
│   ├── mode-proof-audit.md
│   ├── mode-reviewer2.md
│   ├── mode-qc-audit.md
│   ├── mode-presubmission-audit.md
│   ├── deliverables.md
│   ├── journal-jmlr.md
│   ├── journal-general.md
│   └── house-rules.md                ← edit this to customize
├── templates/
│   ├── jmlr-main.tex                 Compile-tested JMLR manuscript template
│   ├── audit-report.tex              Compile-tested PDF audit report template
│   └── findings-example.json         Example input for build_review_files.py
└── scripts/
    ├── latex_scan.py
    ├── qc_checks.py
    └── build_review_files.py
dist/statistical-manuscript-toolkit.zip   Ready-to-upload skill for the Claude apps
```

## Installation

### Claude apps (claude.ai, desktop, mobile)

Skills need code execution to be turned on.

1. Download [`dist/statistical-manuscript-toolkit.zip`](dist/statistical-manuscript-toolkit.zip).
2. In Claude, open **Customize → Skills**, click **+**, choose **Create skill → Upload a skill**, and select the ZIP.
3. Turn the skill on. Claude uses it automatically when a request matches; you can also ask for it by name ("use the statistical manuscript toolkit to …").

To build the ZIP yourself, zip the skill folder itself (not its contents) so the archive contains `statistical-manuscript-toolkit/SKILL.md`:

```bash
cd skills && zip -r ../statistical-manuscript-toolkit.zip statistical-manuscript-toolkit -x '*/__pycache__/*'
```

### Claude Code

As a plugin, from this repository's marketplace:

```
/plugin marketplace add dfmaale/statistical-manuscript-toolkit
/plugin install statistical-manuscript-toolkit@dfmaale-skills
```

Or copy the skill folder into your personal skills directory:

```bash
git clone https://github.com/dfmaale/statistical-manuscript-toolkit.git
cp -r statistical-manuscript-toolkit/skills/statistical-manuscript-toolkit ~/.claude/skills/
```

### Requirements for the scripts

* Python 3.9+ with `openpyxl` and `python-docx` (`pip install openpyxl python-docx`)
* `poppler-utils` (`pdftotext`, `pdftoppm`, `pdfinfo`) for PDF audits
* A TeX distribution with `pdflatex` for LaTeX drafting and audits
* Optional: LibreOffice, used by `build_review_files.py --verify` to recalculate the workbook headlessly

The Claude apps' code-execution environment usually has these already; Claude installs what is missing.

## Using the scripts directly

```bash
S=skills/statistical-manuscript-toolkit/scripts

python3 $S/latex_scan.py main.tex --journal jmlr          # or --journal general
python3 $S/qc_checks.py extract main.pdf                  # page-marked text
python3 $S/qc_checks.py xref main_raw.txt supplement_raw.txt
python3 $S/qc_checks.py se coverage.csv                   # columns: label,p,se
python3 $S/qc_checks.py rate widths.csv --expected -0.5   # columns: n,value[,group]
python3 $S/build_review_files.py findings.json --outdir . --verify
```

## Customizing

* **House rules:** edit `references/house-rules.md`. The defaults are: no roadmap sentences directly under headings; capitalized, semicolon-separated keywords; table captions that begin with a title, placed below the table in plain text.
* **Journal profile:** add a `references/journal-<name>.md` modeled on `journal-general.md` and mention it in Section 1 of `SKILL.md`.
* **Maintenance:** in `SKILL.md`, never put a dollar sign immediately before a digit (write `${1-\alpha}$`); skill arguments are substituted for a dollar sign followed by a digit.

## Responsible use

* The skill helps you check and improve work; it does not replace expert judgment, and every finding should be read before it is acted on.
* Manuscripts under peer review are confidential. Before using the review modes on someone else's submission, check the journal's and publisher's policy on AI tools in peer review. The skill itself never uploads manuscript text to outside services or searches the web for it.

## Acknowledgments

The quality-control audit mode and the verification rules adapt techniques from a JASA Applications and Case Studies quality-control checklist. The JMLR templates are built on the official [JMLR style file](https://github.com/JmlrOrg/jmlr-style-file). The simulation guidance follows the ADEMP framework of Morris, White and Crowther (2019, *Statistics in Medicine*).

## Citation

If the toolkit helps your work, please cite it (see [`CITATION.cff`](CITATION.cff)):

> Maale, F. D. (2026). *Statistical Manuscript Toolkit: a Claude skill for statistical methodology manuscripts* (Version 1.0.0) [Computer software]. https://github.com/dfmaale/statistical-manuscript-toolkit

## License

[MIT](LICENSE) © 2026 Faustus Domebale Maale
