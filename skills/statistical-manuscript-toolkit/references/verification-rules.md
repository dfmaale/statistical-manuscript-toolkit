# Verification Rules (Quality-Control Layer)

These rules apply to every review and audit mode: proof audit, Reviewer #2, QC audit and pre-submission audit. Their purpose is that every finding in a report is one the authors cannot dispute once they see it. Careful reading catches the obvious problems; scripted and computed checks catch the ones that decide whether a theorem or a table is actually true.

## 1. Look at the rendered page before calling an expression wrong

Text extracted from a PDF is unreliable for mathematics: it drops outer brackets, moves subscripts, reorders inline symbols and interleaves watermark letters (for example a "For Peer Review Only" stamp) into words. Before reporting any equation-level problem, including a typo, render the page and read it:

```bash
pdftoppm -f P -l P -r 110 -png supplement.pdf page    # then view page-P.png
```

Single stray letters that come from a watermark are artifacts, not typos. Supplements often continue the main text's page numbering (printed page 48 may be PDF page 13): work out the offset once, record it, and say in the report which numbering is used.

## 2. Search before claiming something is missing

A wrong "the paper never does X" discredits a whole report. Before writing it, search every file (main text, supplement, LaTeX inputs) for the term and its variants (for example sensitivity, robustness, leave-one-out, outlier, trimming, clipping, odds ratio). When the search strengthens the finding, say what was searched.

## 3. Use the authors' own competing statements

Before calling a step wrong, look for another place where the paper uses the same quantity differently. The strongest finding has the form "Equation (A) and Equation (B) cannot both hold", with both locations in the paper.

## 4. Rule out "different experiment" explanations

Two numbers that differ may come from different experiments (different replicate counts, sample sizes, seeds or subsets). Check before calling them inconsistent. When the difference is legitimate but unexplained, report a captioning or description gap and lower the severity.

## 5. Recompute every number you dispute

Never call a number wrong without recomputing it from the paper's own inputs, in code. Report which values were recomputed and whether they matched.

## 6. Simulate disputed derivations and algorithm steps

When a derivation, fixed point, update rule or monotonicity claim is in doubt, implement the paper's own estimator or iteration on a small synthetic instance and evaluate both the printed form and the candidate correction. A reproduced number (for example "the printed update increases the objective from A to B, while the majorizer's minimizer decreases it to C") settles the question.

## 7. Record what was verified as correct

Every audit lists the checks that passed, specifically enough to show they were done ("all 27 figure captions match the table cell for cell", "identity (S.12) verified by substitution", "the stated rate reproduced numerically at n = 500 and 2000"). This tells the authors where not to spend effort, shows the audit was systematic, and makes the real findings harder to dismiss. Also list passes that found nothing. Aim for this section to be a substantial share of an audit report (roughly a third), less for a Reviewer #2 report.

## 8. Derive the priorities from this manuscript only

The priority list and overall verdict come from this manuscript's findings. Never carry items over from an earlier report or a different paper.

## 9. Keep the manuscript confidential

A manuscript under review is confidential. Work on local copies only; do not upload its text to outside services, and do not search the web for the manuscript itself. Searching for the cited literature is fine.
