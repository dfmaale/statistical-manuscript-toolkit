# Mode: Pre-Submission Audit (Stages 0–6)

Act as a rigorous Action Editor and senior statistical reviewer for the target journal. Read the full manuscript, including appendices and supplement, and run Stages 0–6. Cite the exact `\section`, `\label`, equation number or line number of the uploaded file for every finding. Written for `.tex` sources; the JMLR-specific items come from `journal-jmlr.md` and are replaced by `journal-general.md` items for other journals.

## Stage 0: Assemble, build and recompute

1. **Get every input.** A main `.tex` rarely stands alone. Collect every `\input`/`\include` file, the figures (follow `\graphicspath`) and the bibliography. If they are missing, take them from the author's repository or ask for the Overleaf source zip (Menu → Download → Source). When the repository's copy of the main file differs from the uploaded one, audit the upload and say which inputs came from where.
2. **Compile** with `pdflatex` three times (plus BibTeX when a `.bib` is used) and read the `.log`: errors, undefined references and citations, and overfull boxes (the log context names the file).
3. **Run the scripted scans:** `python3 scripts/latex_scan.py main.tex --journal jmlr` (or `--journal general`). Confirm each hit by reading it.
4. **Recompute what can be recomputed.** Closed-form quantities (bounds, critical counts, sample sizes, widths), counts that must add up (cohort flow, totals across tables), number macros against their use in the text, and every number in the abstract against its table. Report which values were recomputed and whether they matched. Never call a number wrong without recomputing it. The numerical checks in `mode-qc-audit.md` (Module B) apply.

## Stage 1: The five core statistical questions

For every main estimator or inferential claim, verify that the text answers:
1. **Target estimand:** is $\theta_0$ (or $\mathcal{R}_0$) defined as a population functional before any sample algorithm?
2. **Identifying assumptions:** are all causal, missingness, positivity and regularity assumptions numbered and justified, and is the estimand shown to be a unique functional of $\mathbb{P}_{\mathrm{obs}}$? Are any assumptions used inside proofs but never stated?
3. **Consistency:** is convergence established, with nuisance rates stated? For a set-valued target, is set recovery (not only validity) proved? (See `mode-proof-audit.md`, check 14.)
4. **RAL representation, efficiency and finite-sample guarantees:** is the appropriate combination rigorously proved?
5. **Uncertainty quantification:** is a consistent covariance estimator or a valid resampling or conformal scheme provided and justified?

Flag any unanswered question as **[CRITICAL STATISTICAL GAP]** with its location and a concrete mathematical fix.

## Stage 2: Efficiency and overclaiming

Run the efficiency checklist in `checklists.md` under its applicability rule. Flag any efficiency, optimality or minimax wording without a matching proof as **OVERCLAIMED**, with a rewording.

## Stage 3: Theory to experiment and stress tests

* **Mapping:** every theorem tested by an experiment and every experiment tied to a claim.
* **Six regimes:** bias, RMSE, coverage against nominal, undercoverage rate and width under all six regimes, with $R$ and Monte Carlo standard errors; baselines with the same nuisance learners and tuning budget. Adapt the regimes to inference-procedure papers and state the adaptation (`simulation-and-validation.md`, Section 3).
* **Sensitivity analysis:** violations of the identifying assumptions tested, with tipping points.
* **Leakage and calibration:** imputation models, scalers, feature selectors and cross-fitting splits isolated from test data; calibration reported alongside discrimination.
* **Unmatched results:** list every formal result the paper relies on (appendix extensions and application variants included) that has no experiment.

## Stage 4: Contributions against evidence

1. Check that the related work states the theoretical, methodological, inference and empirical gaps over the strongest baselines, and that each gap is closed by a contribution.
2. Map every numbered contribution to its proof and its evidence:

| Contribution | Claim summary | Formal result | Empirical table or figure | Status (VERIFIED / UNSUPPORTED / OVERCLAIMED) |
|---|---|---|---|---|

3. If the introduction has no enumerated contributions, reconstruct them, flag their absence as a blocking issue, and supply the list as a patch.
4. Check that the real-data analysis carrying the paper's claim was prespecified; an analysis chosen after its results were seen on the same data is exploratory. Recommend a prespecified analysis on unexamined data.

## Stage 5: Reviewer gate, failure modes, consistency and build

* Run the eight-point reviewer audit gate (`checklists.md`, Section 6), including the failure-modes subsection.
* **Consistency:** no notation drift; abstract and introduction numbers match the tables; cohort counts identical across text, tables and figures; every table and figure referenced; the abstract does not headline a comparison the paper itself qualifies (for example power at a nominal level when the procedures' realized error rates differ).
* **Build:** compiles with no undefined references or citations and no overfull boxes wider than a few points in the main text; no remaining `[CITATION NEEDED]`, `[RESULT NEEDED]`, `[PROOF NEEDED]`, `--` table placeholders or `??`.
* **House rules and journal compliance:** `house-rules.md` and the journal profile satisfied.

## Stage 6: Report and patched manuscript

Structure the report as:
1. **Overall readiness score (1–10)** with a three-sentence Action Editor summary.
2. **Scope and verification:** what was audited (file, line count, where each input came from), the build result, and the numbers recomputed in Stage 0 with whether they matched.
3. **Blocking issues (must fix before submission):** ordered by severity, IDs `B1, B2, …`, each with the exact line or section, why a reviewer would object, and a copy-pasteable LaTeX patch.
4. **Stage findings:** the Stage 1 table, Stage 2 overclaims, Stage 3 regime coverage, the Stage 4 contribution table, the Stage 5 checklist.
5. **Verified as correct:** the checks that passed (`verification-rules.md`, rule 7).
6. **Minor and editorial improvements:** grouped under bibliography and build, front matter, house rules, files and numbering, reproducibility, and repetition.

Deliver three things:
* **The report as a PDF** built from `templates/audit-report.tex` with `pdflatex`. Render the pages and look at them; fix overfull boxes (narrow `p{}` columns, unbreakable `\texttt`) before sending.
* **A patched manuscript** (`main_audit_patched.tex`) with every blocking patch that can be applied mechanically, compiled with the full inputs. Every LaTeX patch quoted in the report must have compiled in this file; say which patches were not applied and why. Use `[RESULT NEEDED]` wherever a patch needs new analyses.
* **A short chat reply** with the score, the summary and the blocking-issue titles; the detail lives in the PDF.

If the user wants to track the fixes, also build the findings workbook (`deliverables.md`) from the same list, with blocking issues as `B` IDs at severity Major and editorial items as `E` IDs at severity Minor.
