# Simulation, Sensitivity, Application and Reproducibility

## 1. Theory-to-Experiment rule (bidirectional)

Every theorem corresponds to at least one simulation experiment, and every experiment corresponds to at least one theoretical claim. Summarize the pairing in a Theory-to-Experiment Mapping table (Theoretical result | Experiment | Regimes | Metrics). Typical pairings:

| Theoretical result | Experiment |
|---|---|
| Consistency | Increasing $n$; bias and RMSE shrink |
| Rate of convergence | Increasing $n$; log–log slope matches the theorem |
| Coverage theorem | Coverage study at the nominal level |
| Robustness or double robustness | Misspecification study (one nuisance wrong, then both) |
| Efficiency | Asymptotic variance, SE ratio or interval-width comparison |

Appendix extensions and reporting variants used in the application need an experiment too.

## 2. ADEMP design

Describe each study by its Aims, Data-generating mechanisms, Estimands, Methods and Performance measures (Morris, White and Crowther, 2019, *Statistics in Medicine*; verify the BibTeX key before citing).

* **Aims:** the exact hypotheses tested (finite-sample bias, coverage under misspecification, efficiency gain).
* **Data-generating mechanisms:** sample sizes, dimension, correlation structure, missingness mechanism and rate, noise level and tail behavior.
* **Estimands:** restate the true target values, and show how they were derived from the data-generating parameters (check them numerically; see `mode-qc-audit.md`, check B5).
* **Methods:** the strongest relevant comparators (naive or complete-case, parametric, best existing method), not weak strawmen, under identical data-generating mechanisms, nuisance learners and tuning budgets.
* **Performance measures:** bias, empirical SE, model-based SE, MSE or RMSE, empirical coverage, undercoverage rate and interval or region width, each with its Monte Carlo standard error.

## 3. Six-regime coverage stress tests

Report point-estimation (bias, RMSE) and inference (empirical coverage against nominal ${1-\alpha}$, undercoverage rate, width) under:

1. Correct specification (benchmark: coverage near nominal).
2. Mild nuisance or model misspecification.
3. Severe misspecification (rate or product-rate conditions violated; documents where the guarantees break).
4. Small sample size $n$.
5. High dimension $d$.
6. Covariate or distribution shift.

If a regime is irrelevant to the method, say why instead of omitting it silently. For a paper whose contribution is an inference procedure rather than an estimator with nuisance models, adapt the regimes: "misspecification" becomes violations of the sampling assumptions behind the guarantee (dependence, clustering, non-i.i.d. or without-replacement sampling), and "high dimension" becomes the size of the simultaneous family. State the adaptation.

## 4. Monte Carlo reporting

* State the number of replications $R$ and the seeds.
* Report a Monte Carlo standard error for every performance measure. For coverage, MCSE $= \sqrt{\hat p(1-\hat p)/R}$: about 0.97 percentage points at 95% with $R = 500$, about 0.69 with $R = 1000$.
* Choose $R$ so the MCSE is smaller than any coverage deviation the paper claims.
* Do not bold the proposed method by default. Bold only differences larger than two MCSEs, and say so in the caption.
* Tables printed as `p (SE)` can be checked mechanically: `python3 scripts/qc_checks.py se table.csv` infers $R$ and flags entries whose SE does not fit their rate.

## 5. Sensitivity analyses

* Vary departure parameters from the identifying assumptions systematically (an MNAR selection parameter $\Gamma$, unmeasured confounding, heavy-tailed noise, covariate shift) to locate breakdown points and build sensitivity intervals.
* The null value of each sensitivity parameter must reproduce the primary analysis.
* Report the tipping point at which conclusions change and a domain-justified plausible range.

## 6. Real-world data application

* **Question first.** State the scientific question the application answers and the data source.
* **Cohort.** Data provenance, inclusion and exclusion criteria with counts (a CONSORT or STROBE-style flow diagram), and preprocessing.
* **Missing data.** Missingness rates by variable and cohort; handle missingness transparently instead of unverified complete-case deletion.
* **Leakage-free validation.** Temporal or site-based splits defined before any imputation, feature selection, scaling or tuning; every preprocessing step fit on development data only. Report shift diagnostics between source and target.
* **Metrics.** Discrimination (AUROC, AUPRC) or accuracy (RMSE for continuous outcomes), calibration (slope and intercept, expected calibration error, Brier score, reliability plots), subgroup results, and uncertainty region widths. Interpret in domain terms alongside statistical uncertainty.
* **Prespecification.** An analysis chosen after its results were seen on the same data is exploratory and cannot serve as confirmatory evidence.
* **Ethics.** IRB approval or data use agreement where applicable.

## 7. Reproducibility statement

* **Code and version lock:** public repository URL with pinned environment files (`environment.yml`, `requirements.txt` or `renv.lock`), an archived DOI, and a named script that regenerates every table and figure.
* **Data availability:** data set version, access protocol (for example PhysioNet credentialing for MIMIC-IV), and cohort extraction scripts.
* **Compute budget and runtime:** hardware (CPU/GPU, RAM) and wall-clock runtime against baselines.
* **Random seed protocol:** number of seeds or replications, PRNG seeding strategy, and how error bars are computed.
