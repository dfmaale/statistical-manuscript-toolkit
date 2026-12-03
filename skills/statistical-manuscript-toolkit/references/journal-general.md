# Journal Profile: General Statistics and Biostatistics Journals

For Statistics in Medicine, Biometrics, JASA (Theory and Methods; Applications and Case Studies), Biostatistics, JRSS-B, Annals of Applied Statistics and similar venues. Requirements change: before drafting from scratch or auditing for submission, read the journal's current author guidelines and record the limits that apply (word or page limit, abstract length and format, number of tables and figures, supplementary-material rules, data and code policy, reference style).

## 1. Shared expectations

* Use the compact seven-part flow (`manuscript-blueprint.md`, Section 3) unless the journal's template says otherwise.
* Abstract of 150–250 words, structured or unstructured as the journal requires.
* Main text carries statements and proof sketches; full proofs go to an appendix or the online supplement.
* Simulation details that do not fit go to the supplement, but the Theory-to-Experiment mapping and the headline coverage results stay in the main text.
* The supplement must agree with the main text exactly: run the QC audit (`mode-qc-audit.md`) before every submission and resubmission.

## 2. Notes by journal type

* **Methods journals (Statistics in Medicine, Biometrics, Biostatistics, JASA T&M, JRSS-B):** the estimand, identification and theory carry the paper; simulations must be ADEMP-structured with Monte Carlo standard errors; a real-data illustration is expected in most biostatistics venues.
* **JASA Applications and Case Studies and similar application venues:** the scientific question leads, and the real-data analysis is the core of the paper. As structural heuristics (check them against the current guidelines): every scientific question stated early should be answered by a specific subsection, table or figure; the real-data analysis should take a substantial share of the main text (a QC heuristic is more than a quarter of the main-text pages); simulations should be summarized briefly in the main text (about a page) with details in the supplement; model checking, sensitivity analyses, a competing method and uncertainty on the headline results should all be present. `mode-qc-audit.md`, Module C counts these.
* **JASA reproducibility:** invited revisions to JASA (both Applications and Case Studies and Theory and Methods) must include code, data and a workflow that reproduce the results, documented through the Author Contributions Checklist (ACC) form; see the JASA reproducibility guide (jasa-acs.github.io/repro-guide) for the current checklist. Prepare these materials alongside the manuscript, not after the first decision.

## 3. LaTeX

Use the journal's own class or template when one exists, and do not override its margins, fonts or spacing. The general rules in `principles-and-notation.md` and the LaTeX hygiene items in `checklists.md` apply. `python3 scripts/latex_scan.py main.tex --journal general` runs the checks that do not depend on JMLR's rules.
