# Manuscript Blueprint

The full blueprint has twelve parts and suits archival venues such as JMLR. Shorter journals (Statistics in Medicine, Biometrics, JASA) compress it into the seven-part flow in Section 3; the content requirements stay the same, only the packaging changes.

## 1. Track weights

Adapt the structural weight to the paper's primary track:

1. **Statistical methodology and health data science (default):** about 40% formulation, identifiability and theory; about 60% theory-mapped simulations, stress tests, sensitivity analyses and clinical or domain validation.
2. **Pure machine learning theory:** about 70% problem setup, assumptions, main theorems and proof sketches; about 30% illustrative experiments and appendices.
3. **Applied ML, benchmark and data papers:** about 30% problem formulation and leakage-free pipeline; about 70% external validation, calibration, subgroup analysis and ablations.
4. **Open-source software (for example JMLR MLOSS):** API design, architectural benchmarks, test coverage, documentation and an OSI-approved license.
5. **Applications and case studies (for example JASA ACS):** the scientific question leads; the real-data analysis is the core of the paper and the methodology serves it (see `journal-general.md`).

## 2. The twelve-part blueprint

### 2.1 Abstract and keywords
* One self-contained paragraph, no citations or complex notation: the problem, the methodological and inferential gap, the proposed estimator or region, the identifiability and theoretical guarantees, and the key empirical findings. Every sentence must carry information. General journals: 150–250 words, structured or unstructured as the journal requires (Background/Problem → Methodological gap → Proposed framework → Guarantees → Key findings and impact).
* Keywords follow (5–7 terms; format per `house-rules.md` and the journal profile).

### 2.2 Introduction
* **Motivation and bottleneck:** open with the substantive scientific or operational problem (clinical decision-making, distribution shift, incomplete longitudinal records) and explain why existing estimators or predictive models fail (informative missingness, shift, uncalibrated uncertainty sets).
* **Enumerated contributions** with active phrasing and exact cross-references, for example:
  > *Our contributions are fourfold:*
  > *1. **We introduce** [method, estimator or tolerance region] to estimate [target quantity] under [problem setting] (Sections X–Y).*
  > *2. **We establish** sufficient conditions for nonparametric identifiability under [mechanism] (Section X, Proposition Y).*
  > *3. **We establish** [only what is proven: consistency, a regular asymptotically linear (RAL) representation, semiparametric efficiency, finite-sample error bounds, or coverage guarantees] (Sections X–Y, Theorems K–L).*
  > *4. **We demonstrate** finite-sample coverage across theory-mapped stress tests, sensitivity to assumption violations, and empirical utility on synthetic benchmarks and [real-world data set] (Sections X–Y).*
  A shorter journal may group contributions as Methodological, Theoretical and Empirical/Software.
* **Claim calibration** as in `principles-and-notation.md`.
* **Notation summary** mapping symbols to the conventions in `principles-and-notation.md`.

### 2.3 Related work (four-gap architecture)
Open with a substantive positioning claim (the capability no existing method provides in this setting, with citations), then four parts:
* **Theoretical gap:** limits of existing identifiability conditions, convergence rates, efficiency bounds or nonasymptotic guarantees.
* **Methodological gap:** structural flaws in prior estimators (parametric specifications, inability to handle joint missingness and shift).
* **Inference gap:** methods that estimate point targets well but lack valid uncertainty quantification, confidence sets or finite-sample coverage.
* **Empirical or practical gap:** missing validation regimes in prior work (calibration metrics, coverage stress tests, sensitivity analyses under mechanism violations, leakage-free clinical or external validation).

Every gap claimed here must be closed by a numbered contribution in the Introduction. In a shorter journal the four gaps can live inside the Introduction as one or two paragraphs.

### 2.4 Statistical setup and target estimand or region
Define the full-data distribution $\mathbb{P} \in \mathcal{P}$, the observed-data structure $O$, and the target estimand $\theta_0 = \Psi(\mathbb{P})$ (or target region $\mathcal{R}_0$), independent of any estimation algorithm.

### 2.5 Identifiability
* State each identifying assumption in a numbered `assumption` environment (SUTVA, positivity or overlap, MAR or MNAR mechanisms, covariate or label shift, ignorable treatment assignment, smoothness) and justify its plausibility in the target domain.
* Show that the estimand is a unique functional of the observed-data distribution $\mathbb{P}_{\mathrm{obs}}$ under Assumptions 1–K.

### 2.6 Estimator or region construction
* Present the estimator $\hat{\theta}_n$ (or region $\hat{\mathcal{R}}_n$), the nuisance estimation strategy (for example K-fold cross-fitting), and the optimization objective.
* Give structured pseudocode (`algorithm`/`algorithmic`) for any iterative routine, with explicit inputs, outputs, tuning parameters and per-iteration complexity.

### 2.7 Theory: asymptotics, efficiency and finite-sample guarantees
Establish whichever combination of consistency, asymptotic distribution, semiparametric efficiency, finite-sample bounds or coverage guarantees fits the contribution. Every theoretical claim answers five questions:
1. **What is being estimated?** Link to the estimand in 2.4.
2. **Under what assumptions?** Cite assumption numbers; state nuisance-rate or product-rate conditions explicitly.
3. **Is the estimator consistent?** State the rate or the consistency theorem. For a set-valued target, consistency means recovering the true set, not only containment.
4. **What is the RAL representation, limit distribution, efficiency bound or finite-sample bound?** For example $\sqrt{n}(\hat{\theta}_n - \theta_0) = \mathbb{G}_n \varphi + o_p(1)$. Claim efficiency only when $\varphi = \varphi_{\mathrm{eff}}$ is proven and the efficiency checklist in `checklists.md` is complete. Add nonasymptotic concentration or coverage bounds when appropriate.
5. **How is uncertainty quantified?** Analytic covariance estimator, influence functions, or a justified bootstrap or conformal procedure.

Title each theorem by what it proves; drop "Efficiency" from a title unless efficiency is proven. The main text gives statements and intuitive proof sketches; full proofs go to an appendix or supplement.

### 2.8 Confidence region and practical inference
Separate the practical construction from the asymptotic theorems: the exact construction of confidence intervals, simultaneous bands or tolerance regions $\mathcal{C}_{n,1-\alpha}$; the covariance estimator $\hat{\Sigma}_n = \mathbb{P}_n[\hat{\varphi}\hat{\varphi}^\top]$; multiplicity handling; finite-sample degrees-of-freedom or multiplier adjustments. A reader must be able to reproduce the region from the text alone.

### 2.9 Simulation studies and coverage stress tests
Theory-mapped ADEMP design with six stress-test regimes and Monte Carlo standard errors. See `simulation-and-validation.md`.

### 2.10 Sensitivity analyses
Vary departures from the identifying assumptions systematically. See `simulation-and-validation.md`.

### 2.11 Real-world application and reproducibility
Leakage-free validation, cohort flow, missing-data handling, calibration and a reproducibility statement. See `simulation-and-validation.md`.

### 2.12 Discussion, failure modes and back matter
* Summarize the main finding, methodological trade-offs and computational complexity ($\mathcal{O}(\cdot)$).
* **Dedicated failure-modes subsection:** the conditions under which the guarantees or finite-sample coverage break down, such as positivity or overlap violations; extreme sparsity (for example $s \log d \gtrsim \sqrt{n}$, where sparse nuisance estimators lose $o_p(n^{-1/4})$ rates); heavy-tailed outcomes; dense missingness; covariate shift beyond support overlap; weak or slowly converging nuisance learners.
* State explicitly what is **not** established (for example, no optimality or minimax result) and which stress-test regimes showed coverage failure, with guidance on detecting those conditions in practice. Tie future work to these gaps.
* Appendices or supplement: proofs of main results; efficiency and influence-function derivations; additional simulation and stress-test results; cohort extraction and hyperparameter grids.
* Back-matter order follows the journal profile (JMLR: acknowledgments, then appendices, then bibliography).

## 3. Compact seven-part flow for general journals

| Part | Blueprint sections it absorbs |
|---|---|
| 1. Abstract | 2.1 |
| 2. Introduction (problem, literature by mechanism, gaps, contributions) | 2.2, 2.3 |
| 3. Problem formulation and proposed methodology (estimand, assumptions, identifiability, estimator, pseudocode) | 2.4, 2.5, 2.6, 2.8 |
| 4. Theoretical properties (statements and sketches; proofs in the appendix) | 2.7 |
| 5. Simulation studies (ADEMP, stress tests, sensitivity) | 2.9, 2.10 |
| 6. Real-world data application | 2.11 |
| 7. Discussion and limitations (trade-offs, complexity, failure modes, future work) | 2.12 |

Even in the compact flow, keep the estimand defined before the estimator, the assumptions numbered, and the Theory-to-Experiment mapping explicit (it can be a sentence per theorem rather than a table).
