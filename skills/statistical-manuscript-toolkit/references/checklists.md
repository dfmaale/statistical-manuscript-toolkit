# Checklists

Each checklist is used by one or more modes; in the review workbook, each item becomes a row of the *Checklist* sheet with a result of `Pass`, `Partial`, `Fail` or `N/A` (use `N/A` when the reviewed material does not contain that part).

## 1. Reproducibility and verification (all drafted or reviewed material)

- [ ] **LaTeX hygiene.** Equations use proper environments (`align*`, `equation`); operators are upright (`\operatorname*{arg\,min}`, `\mathbb{E}`, `\operatorname{Var}`, `\top`); cross-references (`\ref`, `\eqref`) resolve; only referenced or central equations are numbered.
- [ ] **Uncertainty quantification.** Every point estimate in tables or text has an interval, standard error or coverage metric.
- [ ] **Diagnostic stress tests.** Sensitivity analyses cover violated assumptions (unmeasured confounding, heavy-tailed noise, covariate shift).
- [ ] **Code and data availability.** A reproducibility statement names software and versions, random seeds, and data access protocols.

## 2. ADEMP components (simulation studies)

- [ ] Aims stated as testable hypotheses.
- [ ] Data-generating mechanisms fully specified.
- [ ] Estimands restated, with true values derived and checked.
- [ ] Methods include the strongest relevant baselines under identical conditions.
- [ ] Performance measures reported with Monte Carlo standard errors.

## 3. Semiparametric efficiency (when applicable)

Items 1–3 and 5 are required whenever efficiency is claimed; items 4 and 6 whenever an RAL representation is derived with machine-learning nuisance estimators. If efficiency is not claimed, say so and remove all efficiency language.

- [ ] 1. Efficient influence function derived (pathwise differentiation; mean zero verified).
- [ ] 2. Tangent space characterized (nonparametric or semiparametric).
- [ ] 3. Efficiency bound stated: $\Sigma_{\mathrm{eff}} = \mathbb{E}[\varphi_{\mathrm{eff}}(O)\varphi_{\mathrm{eff}}(O)^\top]$.
- [ ] 4. RAL representation proven: $\sqrt{n}(\hat{\theta}_n - \theta_0) = \mathbb{G}_n \varphi + o_p(1)$, with $\varphi = \varphi_{\mathrm{eff}}$ when efficiency is claimed.
- [ ] 5. Estimator shown to attain the bound (local efficiency and double robustness discussed).
- [ ] 6. Cross-fitting justified (machine-learning nuisances used without Donsker conditions).

## 4. Theory-to-Experiment mapping

- [ ] Every theorem maps to at least one simulation experiment.
- [ ] Every simulation experiment maps back to a stated theoretical claim.

## 5. Coverage stress tests

- [ ] Correct specification
- [ ] Mild misspecification
- [ ] Severe misspecification
- [ ] Small $n$
- [ ] High dimension $d$
- [ ] Distribution shift

## 6. Reviewer audit gate (final pre-submission gate)

- [ ] 1. **What is the estimand?** Defined in population terms before any estimator?
- [ ] 2. **Why is it identifiable?** Assumptions 1–K stated, justified, and a unique functional of $\mathbb{P}_{\mathrm{obs}}$ established?
- [ ] 3. **Why is a new estimator needed?** The four gaps over the strongest baseline articulated?
- [ ] 4. **Is inference valid?** RAL representation, efficiency comparison if claimed, and a rigorous confidence-region construction?
- [ ] 5. **Are finite-sample guarantees demonstrated?** Asymptotic and nonasymptotic results as appropriate, and the six stress-test regimes with MCSEs?
- [ ] 6. **Are simulations tied to theory?** Bidirectional mapping verified?
- [ ] 7. **Is real-world utility demonstrated and are failure modes explicit?** Calibration, subgroup checks and a failure-modes subsection?
- [ ] 8. **Is the work reproducible and journal-compliant?** Repository URL, version lockfile, data statement, runtime table, seed protocol, uniform notation, no hype words, every numbered equation referenced, the journal profile's formatting rules and `house-rules.md` satisfied.

## 7. Delivery checks (every review or audit before it is sent)

- [ ] Every equation-level finding was confirmed on a rendered page, not only in extracted text.
- [ ] Every claim that something is absent was confirmed by a search of all files (main text, supplement, LaTeX inputs).
- [ ] Every numerical finding was recomputed by code, and the code's output matches what the report says.
- [ ] Differences between tables were checked for a "different experiment" explanation.
- [ ] Page numbers state whether they are printed or PDF page numbers.
- [ ] Severity counts in the summary equal the number of findings listed.
- [ ] The priority list and recommendation come from this manuscript's findings only, never from an earlier report.
- [ ] The output files were reopened (or rendered) and checked by eye.
