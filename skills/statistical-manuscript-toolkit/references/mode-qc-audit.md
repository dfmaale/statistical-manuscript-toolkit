# Mode: Quality-Control (QC) Audit

A QC audit looks for **verifiable defects**: things that are wrong, missing or inconsistent as printed, which the authors cannot dispute once shown. It complements an editorial review (significance, novelty, fit) and does not replace it. Use it to check your own manuscript before submission, or someone else's main text and supplement when asked to "QC", "check consistency", "check the numbers" or "verify the supplement".

Every finding passes the rules in `verification-rules.md` before it is written.

## 0. Setup

```bash
python3 scripts/qc_checks.py extract main.pdf        # writes main_layout.txt and main_raw.txt with page markers
python3 scripts/qc_checks.py extract supplement.pdf
```

Record: manuscript title or ID, page counts, the printed-versus-PDF page offset of the supplement, the list of theorems, lemmas and assumptions, and the list of tables and figures in each file. Create a task list with one item per module below plus "verify and build the files".

## 1. Module A: main text and supplement agree

**A1. Resolve every cross-reference.** Find every main→supplement and supplement→main reference and confirm each target exists and says what the citing sentence claims. Then invert: list every table, figure and algorithm defined in the supplement and count the citations to it, allowing for ranges ("Figures S5–S31"). Report dangling references (cited but undefined) and orphans (defined but never cited).
```bash
python3 scripts/qc_checks.py xref main_raw.txt supplement_raw.txt
```

**A2. Statement versus proof.** Compare each theorem's stated conditions with the conditions its proof uses (the three patterns in `mode-proof-audit.md`, step 2). This is usually the highest-yield pass.

**A3. One-to-one displays.** When the supplement has one figure or panel per row of a main table, check the count, identifiers and order, look for duplicates, and confirm that every number quoted in a caption equals the corresponding table cell, signs included. When a supplementary table extends a main table, compare the shared columns digit by digit.

**A4. Reference lists.** Works discussed in the main text but listed only in the supplement's bibliography (or the reverse), duplicate author–year entries, and citations with no entry.

**A5. Shared descriptions.** Wherever both files describe the same object (cohort size, inclusion criteria, covariate list and count, prevalence, tuning constants, replicate counts, notation for the same event), line the two descriptions up in a small side-by-side table and put it in the report under the finding: the table is the argument.

## 2. Module B: numbers and claims

Run every check that applies.

**B1. Marginal reconciliation.** When two descriptive tables split the same cohort along different axes (by site and by year, say), their size-weighted marginals must agree for every variable and both must sum to the stated N.

**B2. Standard error against rate.** For simulation tables printed as `p (SE)`, the binomial relation $\mathrm{SE}^2 \approx p(1-p)/R$ lets you infer the replicate count $R$ from the bulk of the table and flag entries that do not fit. This catches transposed digits that reading misses (a coverage printed as 0.552 whose SE matches 0.952). `python3 scripts/qc_checks.py se table.csv` (columns: label, p, se) reports the inferred $R$, the flagged rows, and the rates whose SE would equal the printed SE.

**B3. Convergence rate.** Interval lengths, RMSEs or SEs across increasing $n$ should shrink at the rate the paper's theory implies (usually $n^{-1/2}$). `python3 scripts/qc_checks.py rate n_and_values.csv --expected -0.5` fits the log–log slope. A main table behaving like $n^{-1}$ and a supplementary table like $n^{-1/2}$ for the same estimator is a finding.

**B4. Recompute the paper's own statistic and check orderings.** When a p-value or score is a monotone function of a statistic whose inputs are reported, the ranking by p must equal the ranking by the statistic. Recompute the statistic for every row and count discordant pairs. Also run the weaker dominance check (a row that is better on every input must have a p-value no larger). If dominance holds but the ordering fails, the table fits *some* monotone statistic but not the reported parameters; say exactly that, and search the parameter grid for a value that makes the ordering concordant.

**B5. True parameter values.** When the text says data come from a stated distribution "so the true value is …", derive the true value from the paper's own parameterization, verify it numerically, and compare with the mean estimate at the largest sample size. A common failure is confusing a normalizing constant with its reciprocal. The estimation table is the evidence.

**B6. Arithmetic in the text.** Percentages against counts; flow-diagram totals against the analysis N; confidence intervals that exclude their own point estimate; odds ratios against reported coefficients ($e^{\beta}$); p-values against reported estimate and SE.

## 3. Module C: journal-structure checks (counted, not judged)

Count these; leave the editorial verdict to the reviewer.
* **Questions to answers.** List every scientific question stated in the introduction (or a dedicated section). For each, find the subsection, table or figure that answers it. Report unanswered questions and analyses that answer no stated question.
* **Space allocation.** Main-text pages devoted to the real-data analysis and to simulations (exclude references and appendices). Compare with the journal profile (`journal-general.md`); applications-focused venues expect the data analysis to dominate and simulations to be summarized briefly in the main text.
* **Model checking, sensitivity and baselines.** Search-verified presence or absence of residual or posterior-predictive checks, sensitivity analyses, at least one competing method, and uncertainty on the headline results.
* **Reproducibility materials.** Code and data availability statement; software versions and seeds where results depend on them; the journal's reproducibility requirements.

## 4. Module D: proofs (when there is a theory appendix)

Run the fourteen checks in `mode-proof-audit.md`. Proof findings use IDs `P1, P2, …` and severities Error, Gap, Presentation.

## 5. Severity, IDs and verdict

* Modules A–C: IDs `Q1, Q2, …`, severities **Critical** (changes a reported result or the truth of a stated theorem), **Major** (must be fixed for the paper to be correct or reproducible), **Minor** (presentation, captions, cross-references).
* Module D: IDs `P1, P2, …`, severities **Error**, **Gap**, **Presentation**.
* **Verdict** (computed, not chosen): `Results affected` if any Critical or Error; otherwise `Major fixes needed` if any Major or Gap; otherwise `Minor fixes only` if any finding; otherwise `Clean`. `build_review_files.py` checks that the stated verdict matches the findings.
* **Verified as correct:** mandatory, specific, and a substantial share of the report (`verification-rules.md`, rule 7).
* **Checklist sheet:** one row per pass run (A1–A5, B1–B6, C, D) with Pass, Partial, Fail or N/A and the linked IDs.
* **Priority for revision:** the three to six items the authors should fix first, from this manuscript's findings only.
* **Methods note:** one paragraph listing the passes run and the tools used.

Deliver the workbook and Word report described in `deliverables.md`.
