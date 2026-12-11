# Changelog — cms-paper-review

Authors: Matteo Presilla, with Claude (Anthropic) as co-author.

## v0.3.2 (2026-12-11)
Fixes from a second check of the pull request 3 fixes, and from a review of v0.3.1 by ChatGPT.
- **check_quotes.py:** LaTeX quotes must now match the source literally; only whitespace and line breaks may differ. Before, "datadriven" was accepted for "data-driven". PDF quotes keep the looser matching, because text extraction changes hyphens, ligatures and quotes.
- **check_quotes.py:** a quote from commented-out text is accepted only when the review comment is about the source files or commented-out text, or when the quote itself holds the "%". Before, any comment containing the word "comment" was accepted ("This comment is about wording").
- **check_source.py:** accepts the main `.tex` file as well as a folder, and takes the file's folder as the project. Before, a single file gave the usage message, although SKILL.md said it was accepted.
- **check_style.py:** in a PDF with margin line numbers, an appendix after the acknowledgements or the reference list is checked again. Before, this worked only for PDFs without line numbers, because numbered lines carry no heading label.
- **tests/regression/run_regression.py:** builds a small made-up paper and checks every problem found in the two code reviews (17 cases). The PDF cases need latexmk, pdftotext and pdfplumber, and are skipped without them. Run it after any change to the scripts.
- On the six v0.3 review files of the embargoed test paper, check_quotes.py gives the same result as before these changes.

## v0.3.1 (2026-12-03)
Fixes from the v0.3 validation runs (the v0.3 runs used v0.3 without these).
- **extract_pdf.py:** words in smaller type (abstract, affiliations) were run together ("electroweaksymmetrybreaking"), and the abstract was labelled figure text. Now uses a tighter word-gap threshold, treats only text under 80% of the body size as figure text, and moves rows of bare numbers (tick labels) to figure text. Indentation is now measured against the previous line, so text with narrower margins (the abstract) is no longer split into one paragraph per line.
- **check_quotes.py:** also checks quotes in "Also at" lines, and searches .bib files for quotes from the bibliography.
- **check_source.py:** reports packages and class files in the folder that are loaded only in commented-out lines.
- **Authors** line in SKILL.md and every script.
- Reviewers work in a new, empty folder.
- Corrected the v0.3 example about a word lost after a figure: it was a word placed on the other side of the float, not a typesetting error.

Fixes from the code review of pull request 3:
- **check_quotes.py:** "Also at" lines with a LaTeX location (`sections/intro.tex:45`) were skipped because of the colon in the location; on the test paper this left 10 to 26 quotes per review unchecked. `L45` locations are now resolved to their page through the margin numbers. A LaTeX quote found only in a comment is reported, unless the comment is about the source files. `.bib` locations get the same line check as `.tex`. A quote whose location cannot be checked is reported as "location not checked" instead of counting as found.
- **extract_pdf.py:** margin line numbers are found to the left of the text column, wherever the margin is, and matched to their text line by baseline (they are often in a smaller font). Before, they were found only in the outer 12% of the page.
- **check_source.py:** follows local classes and packages that load other local packages (`\LoadClass`, `\RequirePackage`), so a package needed only through a local class is no longer suggested for removal.
- **check_style.py:** skips only the acknowledgements (and, for PDF text, the reference list), and checks appendices that come after them. Before, it stopped at the acknowledgements.

## v0.3 (2026-12-03)
Fixes from the v0.2 validation run.
- **PDF locations:** `extract_pdf.py` finds paragraphs from the layout (indents, gaps, headings), labels captions and headings, and collects text inside figures into one line per page, so paragraph numbers follow the body text. Line-break hyphens are joined when the joined word occurs elsewhere in the paper.
- **Figures:** pages rendered at 150 dpi, zoom where legends matter; for LaTeX input, render the compiled PDF and check every figure against its caption; read the compiled text for words lost in typesetting.
- **New scripts:** `check_quotes.py` (every quote findable at its location) and `check_refs_pdf.py` (placeholder and duplicate references from a PDF's reference list).
- **check_style.py:** skips acknowledgements, package options and figure text; starts PDF text at the abstract; ignores parts of hyphenated software names; fewer "data is" false hits; new check for words written both with and without a hyphen.
- **check_source.py:** no longer reports commented-out macro definitions.
- **Rules:** before calling two numbers contradictory, check they come from the same analysis and assumptions; format for the same fix at several places; PDF-only reviews ask for a source clean-up before arXiv; reviewers do not read tests/.

## v0.2 (2026-12-03)
Fixes from the first validation run (tests/, 2026-12-03; 0 false comments in 97 graded, 10 problems in the skill).
- **New checks:** `check_bib.py` (missing, duplicate, placeholder references; the same paper under two keys) and `check_source.py` (what arXiv publishes with the source: notes in comments, commented-out sections, unused files). New shared helper `latex_files.py`.
- **Compile step** for LaTeX input; read the log.
- **Rewritten `check_style.py`:** follows `\input`, skips comments and comment environments; reports the minority spelling form (-ise/-ize, modelling/modeling, ...); acronyms used before or without a definition; a/an before acronyms; figure-reference style; LaTeX slips (`$3x3$`, bars outside math, `{\textsc X}`, `Fig~`, space before `~`); macros defined but unused. Noisy rules removed; CMS word rules only with `--cms`. Stops at the reference list for PDF text.
- **Rewritten `extract_pdf.py`:** margin line numbers only when really present; otherwise page and paragraph locations; based on pdftotext.
- **Fix rules:** proposed LaTeX uses only macros the draft defines; no fix may point to commented-out text; check a quantitative claim against its figure and ask how it was computed before asking to drop it; one passage per "Original" quote; the user's file name wins.
- **Classification:** reference problems Type B, reference formatting Type A; caption-versus-figure disagreements Type B, caption wording Type A.
- **Inputs:** guidance per input type; Overleaf prefers the source zip and documents the editor method and fingerprint check.
- **Checklist:** more CMS house-style rules marked [CMS only]; lessons from validation runs.

## v0.1 (2026-12-03)
First version, built and refined in chat.
- Type A = English, style and formatting (including figures); Type B = everything else.
- Modes: full, language, format. Flags: --english, --journal (PRL, PRD, PLB, JHEP, EPJC, SciPost), --max-a.
- Works on CMS drafts and on similar non-CMS drafts (CMS-only rules marked).
- Statistical-analysis correctness checks (Type B).
- Inputs: PDF, LaTeX source, Overleaf project open in Chrome (Overleaf path untested).
- Checklist condensed from CMS PubGuidelines twiki, revision r317 (2026-10-27).
