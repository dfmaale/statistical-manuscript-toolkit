# Writing Principles and Notation

## 1. Tone

* **Precision and rigor.** Write with the formal, objective clarity expected by top-tier peer reviewers. Remove conversational filler, hype and unsupported superlatives.
* **Every sentence carries information.** No roadmap sentences such as "This section describes…" (see `house-rules.md`).
* **Calibrated claims.** A property is claimed only when a numbered result in the paper proves it. "Efficient", "optimal", "minimax", "doubly robust" and "exact finite-sample" each need their own theorem.
* **Mechanism-grouped literature.** Group prior work by mechanism and state each group's theoretical or practical limitation, rather than listing papers one by one.

## 2. Estimand-first organization

Define the target statistical or clinical estimand (or target region) as a functional of the population distribution *before* introducing any estimator, algorithm or loss function. The estimand must not depend on how it is estimated. Every later section points back to it: identifiability shows it is a unique functional of the observed-data law, the estimator targets it, the theorems are about it, and the simulations report bias and coverage for it.

## 3. Typography conventions

* Scalars: lowercase italic ($x, y, n, p$).
* Vectors: lowercase bold ($\mathbf{x}, \mathbf{y}, \boldsymbol{\theta}$).
* Matrices: uppercase bold ($\mathbf{X}, \mathbf{Y}, \boldsymbol{\Sigma}$).
* Random variables versus realizations: uppercase ($X$) versus lowercase ($x$).
* Where conventions collide (for example a random design matrix), state the convention in the notation section and apply it uniformly.
* Operators upright: `\operatorname*{arg\,min}`, `\mathbb{E}`, `\operatorname{Var}`, `\top` for transposes.
* Define every symbol at first appearance. Include a notation summary (table or paragraph) when the paper introduces more than ten custom symbols or operators.

Many inference papers, including most JMLR methodology papers, write parameters non-bold even when vector-valued ($\theta_0 \in \mathbb{R}^d$). Either choice is fine; state it once in the notation section and never mix the two.

## 4. Inference notation (role conventions)

Use these roles consistently across text, algorithms, tables and proofs to prevent notation drift.

| Role | Symbols |
|---|---|
| Laws and models | $\mathbb{P}$ (true full-data law), $\mathbb{P}_{\mathrm{obs}}$ (observed-data law), $\mathcal{P}$ (statistical model) |
| Population targets and nuisances | subscript 0: $\theta_0$, $\mathcal{R}_0$, $\Psi(\mathbb{P})$, $\eta_0$ |
| Finite-sample estimators and sets | hat plus subscript $n$: $\hat{\theta}_n$, $\hat{\mathcal{R}}_n$, $\hat{\eta}_n$, $\mathcal{C}_{n,1-\alpha}$ |
| Covariance | $\Sigma$, $\Sigma_0$ (population), $\Sigma_{\mathrm{eff}}$ (efficiency bound), $\hat{\Sigma}_n$ (estimator) |
| Empirical measure and process | $\mathbb{P}_n = n^{-1}\sum_{i=1}^n \delta_{O_i}$, $\mathbb{G}_n = \sqrt{n}(\mathbb{P}_n - \mathbb{P})$ |
| Influence functions and scores | $\varphi = \varphi(\cdot\,; \theta_0, \eta_0)$ (mean-zero influence function); $\varphi_{\mathrm{eff}}$ only when efficiency is proven; $\psi(O; \theta, \eta)$ (Neyman-orthogonal estimating equation) |
| Identifying map | $m(O; \eta)$, never $\phi$ (avoids a $\phi$/$\varphi$ clash) |
| Norms and convergence | $\lVert\cdot\rVert_2$ (Euclidean), $\lVert\cdot\rVert_{L_2(\mathbb{P})}$ (function norm), $\xrightarrow{p}$, $\xrightarrow{d}$ |

In LaTeX, define macros once (`\Prob`, `\Pn`, `\Gn`, `\E`, `\R`, `\indep`, `\argmin`, `\argmax`; see `templates/jmlr-main.tex`) and use them everywhere.

**Drift to watch for:** `\hat{\theta}` without `_n`; mixed `P` and `\Prob`; `\phi` versus `\varphi`; a hat dropped or added between the theorem and its proof; $k$ versus $K$ versus $K+1$; matrix sizes that do not match vector lengths.

## 5. Placeholders

| Placeholder | Use |
|---|---|
| `[RESULT NEEDED]` | A number, table or figure that requires an analysis not yet run |
| `[PROOF NEEDED]` | A claimed result without a proof |
| `[CITATION NEEDED]` | A claim that needs a source, or a BibTeX key that has not been verified |
| `--` | An empty table cell in a template |
| `[TO DO]` | A revision promised in a response letter but not yet made |

No placeholder may remain at submission; `scripts/latex_scan.py` lists them.
