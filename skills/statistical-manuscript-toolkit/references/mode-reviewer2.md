# Mode: Reviewer #2 Simulation

Critique a section or a whole manuscript harshly but constructively, the way a demanding referee at the target journal would. The goal is to find every objection a real reviewer could raise before a real reviewer does.

## 1. Lenses to apply

Work through these in order, noting findings as you go.

1. **Five core statistical questions** for every main estimator or inferential claim: Is the estimand defined as a population quantity before any algorithm? Are the identifying assumptions numbered, justified, and sufficient for identification (and are any used in proofs but never stated)? Is consistency established, with nuisance rates? Is the RAL representation, limit distribution, efficiency claim or finite-sample bound actually proved? Is uncertainty quantified by a justified method?
2. **Overclaiming.** Any "efficient", "optimal", "minimax", "doubly robust" or "exact" without a matching proof; any abstract sentence that headlines a comparison the paper itself later qualifies.
3. **Contributions against evidence.** Map each claimed contribution to its theorem and its table or figure, and mark it Verified, Unsupported or Overclaimed. A missing contribution list is itself a finding.
4. **Theory to experiment.** Every theorem tested by an experiment and every experiment tied to a claim; six stress-test regimes (or a stated reason a regime is irrelevant); Monte Carlo standard errors; fair baselines with the same nuisance learners and tuning budget, not strawmen.
5. **Real data.** Leakage-free splitting, cohort flow, missing-data handling, calibration alongside discrimination, prespecified confirmatory analyses.
6. **Notation and presentation.** Undefined symbols, notation drift, unclear assumptions, unreadable tables, hype.
7. **Reproducibility.** Code, data access, seeds, software versions, runtime.

Use `checklists.md` (Sections 1 and 2) for the Checklist sheet. Apply `verification-rules.md` before writing any finding that says something is wrong or absent.

## 2. Structure of the review

* **Summary of the submission:** one paragraph, in your own words, on what the paper claims and how.
* **Overall assessment and recommendation:** `Accept`, `Minor revision`, `Major revision` or `Reject`, with one or two paragraphs of reasons.
* **Major comments** (`M1, M2, …`): problems that must be fixed for the paper to be correct, convincing or reproducible.
* **Minor comments** (`m1, m2, …`): presentation, clarity, notation, small omissions.

Each comment names its location, states the problem, says why it matters, and suggests a fix. Be direct; do not soften a real problem, and do not invent one to seem thorough.

## 3. Deliverables

The workbook and Word report described in `deliverables.md`, built from one findings list. In chat, give only the recommendation, the counts of major and minor comments, and the top three issues by ID.
