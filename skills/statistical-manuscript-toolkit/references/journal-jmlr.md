# Journal Profile: JMLR

JMLR prioritizes archival completeness, methodological transparency, statistical validity and reproducibility over page limits. Use the full twelve-part blueprint (`manuscript-blueprint.md`).

## 1. LaTeX setup

Always use the official `jmlr2e.sty` (github.com/JmlrOrg/jmlr-style-file) without overriding margins, font sizes or spacing (no `\geometry`).

* **Preamble:** use the preamble of `templates/jmlr-main.tex` verbatim; it compiles cleanly against the official style file.
  * `jmlr2e` already loads epsfig, amssymb, natbib, graphicx and hyperref. Load any additional packages after it.
  * `jmlr2e` defines `theorem`, `lemma`, `proposition`, `remark`, `corollary`, `definition`, `conjecture`, `axiom`, `example` and `proof`, but **not** `assumption`, so the template adds `\newtheorem{assumption}{Assumption}`. Do not load `amsthm` and do not redefine the built-in environments; `proof` ends with the required filled box.
  * `\Prob`, `\Pn`, `\Gn`, `\E`, `\R`, `\indep`, `\argmin` and `\argmax` are not provided by `jmlr2e`; the template defines them.
  * Definitions, propositions, lemmas, corollaries and theorems share one counter (Definition 1, Proposition 2, Theorem 3, …). Always use `\ref`; never hard-code numbers.
  * Use `\usepackage[preprint]{jmlr2e}` for arXiv versions.
* **Header and metadata:** `\jmlrheading{volume}{year}{1-\pageref{LastPage}}{submitted}{published}{paper-id}{all authors' full names}` with publication fields left as placeholders; `\ShortHeadings{Title-Case Short Title}{Last1 and Last2}`; `\firstpageno{1}`; the action editor in `\editor{}`.
* **Citations:** `natbib` only: `\citep{key}` (parenthetical), `\citet{key}` (textual), `\citep[e.g.,][]{key}` instead of nested parentheses. Never use a citation as a noun ("see (Author, 2020)"); the text must read correctly with parenthetical citations removed. Never guess BibTeX keys; mark unverified keys `[CITATION NEEDED]`.
* **Equations:** number only equations referenced later (or truly central ones). Punctuate display math as part of the sentence; no colon before a display unless the sentence needs one. Write "Equation 1", not "(1)"; capitalize "Figure", "Table", "Section", "Theorem", "Assumption" in references.
* **Abstract:** keep the `%` in `\begin{abstract}%`; JMLR uses the abstract to advertise the paper.
* **Back matter order:** `\acks{...}` (unnumbered "Acknowledgments and Disclosure of Funding") → `\appendix` → `\bibliography{...}`. Acknowledgments go before the appendices, not immediately before the bibliography.
* **Appendices** are lettered via `\appendix` + `\section`.

## 2. Formatting compliance (common errors)

* Title case for the paper title, the `\ShortHeadings` title, and all section and subsection headings.
* All sections numbered; no `\section*`, no `\paragraph`, and no bold unindented run-in text that looks like a heading (use an italic run-in such as `\emph{Proof sketch.}`).
* JMLR requires text between consecutive headings: never stack a `\section` directly on a `\subsection`.
* Floats at top, bottom or on a float page (`[t]`, `[b]`, `[p]`; avoid `[h]`), centered, within margins, near their first reference.
* Dashes as `---` with no spaces; "data set", not "dataset"; footnote markers after punctuation; footnotes as complete sentences; `\url{}` for URLs.
* Theorems numbered consecutively, never by section.
* Bibliography: full first names or initials consistently; title-case venue names; conference names such as "International Conference on Machine Learning (ICML)" without "Proceedings of the"; protect capitals in BibTeX (`{B}ayes`, `{M}arkov`); cite published versions over technical reports.
* Equations kept within margins, especially in appendices.
* `\eqref` prints "(6)" and nests parentheses inside parenthetical text; write `Equation~\ref{…}` instead. Fix by hand, because "the bounds \eqref{…}" must become "the bounds in Equation 6".
* No spacing overrides anywhere: `\floatsep`, `\textfloatsep`, `\intextsep`, `\baselinestretch`, `\linespread`, and `\bibsep`/`\bibhang` in a hand-written bibliography.
* `\graphicspath` and every `\input` point inside the manuscript folder; JMLR and arXiv uploads are self-contained.
* Do not renumber floats across all appendices with one prefix (A1, A2, …); keep the default numbering or number per appendix.
* Use the built-in theorem-like environments rather than custom ones with separate counters.
* Author block: a complete mailing address for each author and no job titles.
* Keywords: JMLR's own formatting checklist asks for lowercase, comma-separated keywords. If `house-rules.md` says otherwise, flag the conflict once before the final submission instead of switching silently.

`python3 scripts/latex_scan.py main.tex --journal jmlr` checks most of these mechanically.

## 3. Templates

* `templates/jmlr-main.tex`: compile-tested manuscript template. For a new manuscript, write it verbatim to `main.tex` next to `jmlr2e.sty` and `references.bib`, then replace every bracketed or instructional placeholder. Table cells marked `--` stay empty until real results exist. Delete the efficiency sentence in the asymptotics theorem unless the efficiency checklist is complete.
* `templates/audit-report.tex`: compile-tested PDF template for the pre-submission audit.
