# Mode: Proof & Derivation Audit

Check mathematical steps for hidden assumptions, dimension mismatches, missing edge cases and false statements. Apply `verification-rules.md` with full force: an equation-level finding is confirmed on a rendered page, and a disputed step is checked numerically.

## 1. Procedure

1. **Inventory.** List every theorem, proposition, lemma and corollary with its stated hypotheses, and every assumption with its number. Note where each proof lives (main text, appendix, supplement page).
2. **Statement against proof.** For each result, list the conditions the proof actually invokes, term by term, and compare them with the statement. Three patterns recur:
   * the proof **adds** a condition the statement omits (then check whether the paper's own simulations or application violate it);
   * the proof **drops** a condition the statement includes but the argument still needs;
   * a supporting lemma is proved under a **stronger** condition than the theorem claims (for example a plug-in assumed consistent while the theorem says it need not be).
   Test every "under the same assumptions as Theorem k": the later proof often uses one more.
3. **Run the checks in Section 2** step by step, theorem by theorem.
4. **Record each finding** tied to the specific equation, line or page, and classify it:
   * **Error:** false as written.
   * **Gap:** a hypothesis is missing, or a step is asserted without argument.
   * **Presentation:** typographic or notational, does not change the truth of the result.
5. **Record what was verified** (identities checked by substitution, rates reproduced numerically, imports matched to their sources).
6. **Verdict:** `Sound` (no errors or gaps), `Sound with gaps` (gaps only), or `Contains errors` (at least one error).
7. **Deliver** the workbook and Word report (`deliverables.md`), IDs `P1, P2, …`.

## 2. The fourteen checks

1. **Hypothesis reconciliation.** Flag every undefined "sufficiently large", "≫" or "under regularity conditions". Check whether two assumptions together force a parameter to be bounded, which makes a stated dependence on that parameter in the rate meaningless.
2. **Substituted bounds.** Re-derive each norm or probability bound that is substituted from a cited condition. The tell is the authors' own different use of the same quantity elsewhere.
3. **Units and dimensions.** A probability bound cannot depend on a quantity with units; matrix and vector sizes must conform; standardizing a Gaussian vector needs $V^{-1/2}$ (a pseudo-inverse gives $N(0, V^{\dagger})$, not $N(0, I)$).
4. **Algebraic identities.** Substitute the symbols into each displayed factorization or expansion; look for sign errors, dropped terms and spurious factors.
5. **Limits, quantiles and boundary cases.** Read limiting statements literally (a quantile at $1-\alpha/2$ versus $\alpha/2$; a supremum over a fixed-radius ball that is infinite; a definition that needs "under the local alternatives"). Every probability statement must be defined at each boundary case the text discusses.
6. **Decorations and indices.** Hats, stars, subscripts and dimensions: $\gamma$ versus $\hat{\gamma}$, $k$ versus $K$ versus $K+1$, multinomial totals, the subscript $n$ on estimators.
7. **Existence of the object.** Does the object the theorem describes exist for the estimator actually used? (A transport map needs an atomless distribution, but a tree-based classifier outputs finitely many values.) Does the criterion have a minimizer? (A joint likelihood with free per-unit latent scores and binary outcomes is often unbounded without a penalty.) Is the statistic the code computes the one the theorem covers?
8. **Exact specification versus approximation.** If validity rests on a parametric family that the paper elsewhere calls an approximation, the null estimand is not exactly zero and $\sqrt{n}\cdot$bias diverges for fixed dimension. State the exact-membership hypothesis the theorem needs.
9. **Uniqueness.** Concavity in one block for fixed values of another does not give a unique joint maximizer. Profile out the nuisance and check the profile.
10. **Efficiency support.** Efficiency of a plug-in over a declared region holds only if the score's support equals that region.
11. **Improvement claims.** "A improves on B" shown by comparing two upper bounds is a Gap: it needs a lower bound for B or a direct comparison. Look for a counterexample cell in the paper's own simulation tables.
12. **Monotone descent.** "The objective does not increase" holds for exact block minimization and majorize–minimize steps, not for gradient steps with an unspecified step size. Check numerically when in doubt (`verification-rules.md`, rule 6).
13. **Imported results.** Paraphrased external theorems carry weight. Compare each one with the exact numbered statement in the cited source: the norm, the constants and the conditions.
14. **Set-valued targets.** For a region or a selected set, validity (the estimate lies inside the true set with high probability) is not consistency (the estimate recovers the true set, for example the interior of the true set lies inside the estimate, which lies inside the true set, with probability tending to at least ${1-\alpha}$). A paper that proves only validity has a Gap; propose the missing proposition.

## 3. Writing a proof finding

Each finding states: the location (theorem, equation, line, page), what the text says, what is wrong or missing, why it matters for the result, and a concrete fix (a corrected display, an added assumption, or the missing argument). When a step was checked numerically, give the numbers.
