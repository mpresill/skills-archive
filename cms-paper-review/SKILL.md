---
name: cms-paper-review
description: Review a paper draft (PDF or LaTeX) in "CMS style review" — Type A comments for English, style and formatting (including figures) and Type B comments for everything else, each with an exact, copy-pasteable fix. Works on CMS papers and on any similar scientific draft (other collaborations, phenomenology, proceedings, theses). Use when the user asks to review, polish, proofread or comment on a draft. Supports a "language only" mode that leaves the content alone.
---

# Paper review in CMS style

**Authors:** Matteo Presilla, with Claude (Anthropic) as co-author. Questions and feedback: Matteo Presilla, via the [skills-archive](https://github.com/mpresill/skills-archive) repository.

Produce reviewer comments on a paper draft in the style of a CMS collaboration-wide review (CWR): **Type A** for English, style and formatting, including figures; **Type B** for everything else (analysis strategy, physics content, paper structure, emphasis, additions and removals). Every comment carries a concrete fix that the authors can paste in.

## Which rules apply

First decide what kind of draft it is, and say so in the review header.

- **CMS paper or PAS**: apply everything, including CMS-only rules (CMS LaTeX macros, abstract must name CMS and the LHC, CMS detector and trigger references, figure labels, "Preliminary" handling).
- **Any other draft** (another collaboration, phenomenology paper, proceedings, thesis chapter, white paper): apply the general language and scientific-style rules in the checklist (grammar, hyphens, numbers and significant digits, acronyms, jargon, cross-references, figures, references). Skip the CMS-only rules, which are marked **[CMS only]** in the checklist. If the draft follows its own house style (another collaboration's guide, a journal template), that style wins over the CMS conventions; note any conflict once in the general comments rather than flagging every instance.
- Physics-specific Type B checks (abstract contents, data set, systematic uncertainties, the statistical analysis section below) apply to experimental papers. For a theory or phenomenology draft, adapt them: check that assumptions, approximations, inputs and validity ranges are stated.

## Modes

Read the mode from the user's request. If none is given, ask once; if nobody can answer, use `full`. The `format` mode is meaningful mainly for CMS drafts; for other drafts it checks only the general rules.

| Mode | Triggered by | What you report |
|---|---|---|
| `full` | "full review", "physics and language", default | Type A and Type B |
| `language` | "language only", "polishing", "--language-only", "don't touch the content" | Type A only. Never change a number, a claim, a method or a conclusion. If you see a content problem, list it in one line at the very end under "Outside scope (not reviewed)", without a fix. |
| `format` | "style guide check", "PubComm check" | Type A limited to style-guide violations (hyphens, numbers, acronyms, macros, reference formatting, figure formatting) |

Optional flags the user may give:
- `--english=american|british` (default: detect from the draft and enforce consistency).
- `--journal=PRL|PRD|PLB|JHEP|EPJC|SciPost` (enables journal-specific checks: abstract length, nested parentheses for APS, and the SciPost list below).
- `--max-a=N` (cap on Type A comments; default no cap, but merge repeated identical issues into one comment).
- `--cms` is implied for CMS drafts: it turns on the [CMS only] word checks of `check_style.py`.

SciPost checks (from the SciPost Physics authoring guidelines; they apply to all SciPost Physics journals). All are Type A unless marked:
- Title fits in about two lines (roughly 150 characters).
- Abstract fits in about 8 template lines (roughly 200 words).
- Authors given as initials and last name, with superscript affiliations; corresponding author marked with an asterisk.
- SciPost LaTeX template preferred. If not used: 10 pt font, `doi` package, `hyperref` for equations and references.
- **Every reference has a DOI link.** SciPost cannot publish otherwise. Flag each reference missing a DOI. References list authors, title and journal.
- Equations, references, figures and tables are hyperlinked.
- Clear sections with short descriptive titles, including an introduction and a conclusion.
- Figures and tables labelled, each with a descriptive caption. No artistic or decorative figures.
- Acknowledgements directly after the conclusion.
- **Funding information** section present, with agencies, grant numbers and the initials of the funded authors.
- Author contributions optional; if present, given with initials. Competing interests stated if applicable.
- Appendices labelled with capital letters.
- Type B: supplementary material (data, code, analysis details) should be in a public repository and linked from the paper. Ask for it if the results depend on code or data that are not linked.
- Type B: no length limit, but SciPost asks to keep only what is needed for peers to reproduce the work. Flag material that could be cut.
- For a CMS paper going to SciPost, the CMS conventions still govern the draft (the guidelines say not to adapt drafts to journal style); report SciPost items as a separate "Journal requirements" list at the end, not as comments.

## Inputs

Which input gives what (from the first validation run):
- **PDF**: the only input that shows figures as readers see them; best for checking figures against captions. Text extraction is imperfect for exact quotes.
- **LaTeX source**: exact quotes, notation, macros, bibliography, compile log, and what arXiv will publish with the source. Prefer it whenever it is available, together with the compiled PDF for the figures.
- **Overleaf**: the same text as the source. Prefer the source zip (Overleaf menu, Download, Source); use the editor only when no download is possible (see below).

### PDF
- Extract the text: `python3 scripts/extract_pdf.py draft.pdf > draft.txt`. If the draft prints margin line numbers, each line is `[p3 L112] ...`: cite `L112`. If not, each body paragraph is `[p3 ¶2] ...`: cite `p3, para 2`. Headings, captions and text inside figures are labelled separately (`[p3 heading]`, `[p3 caption]`, `[p3 figure text]`) and are not counted as paragraphs; cite a caption as `p3, Fig. 1 caption`.
- Work in a new, empty folder (for example `mktemp -d`) so files from earlier work cannot mix in.
- Render every page to an image at 150 dpi (`pdftoppm -r 150 -png draft.pdf page`) and look at all of them: figures, captions, axis labels, tables, panel labels. Zoom in (render the page again at 300 dpi, or crop) wherever a legend, a colour or a small label matters.
- References: `python3 scripts/check_refs_pdf.py draft.pdf` finds placeholders and the same paper cited twice from the printed reference list.
- Quotes must be findable with Ctrl+F in a PDF viewer: never quote across subscripts, symbols or a figure. `scripts/check_quotes.py` checks this (step 5).

### LaTeX source (single file, zip or folder)
- Review only the files that the main file actually compiles: `\input`/`\include` lines that are not commented out. Skip text inside comments, `comment` environments and `\iffalse` blocks, except for the source check in step 2.
- Cite locations as `file.tex:line`, one file at a time (do not number lines across files).
- **Compile** the project if a TeX installation is available (`latexmk -pdf main.tex`, or `pdflatex` + `bibtex` + `pdflatex` twice). Read the log: undefined references or citations, "\end occurred inside a group", missing figures, overfull boxes in the text. Report real problems: broken output is Type B, typesetting glitches are Type A. Do not report warnings caused by the local TeX version (for example a `.bst` file that the local BibTeX cannot run cleanly).
- **Look at the compiled result too.** Render your compiled PDF at 150 dpi and check every figure against its caption and the text, as for PDF input. Read the compiled text (`pdftotext`) where the source is complex: a stray brace or `%` can swallow or garble words that look fine in the source. Text that seems to be missing next to a figure is usually just placed on the other side of the float: check the lines before the figure before reporting it.
- Write fixes as LaTeX. **Use only macros that the draft defines** (`check_style.py` lists them) or standard LaTeX. If a CMS macro would help in a CMS draft, check that the draft loads it; otherwise write plain LaTeX.

### Overleaf project open in Chrome (when you can drive the user's browser)
1. Ask for the source zip first (Menu, Download, Source); with it, follow the LaTeX steps above.
2. Without a zip: open each compiled `.tex` file from the editor's file tree and read its full text with JavaScript: `document.querySelector('.cm-content').cmView.view.state.doc.toString()`. The editor keeps only the visible lines in the page, so copying the page text gives a fragment. Script output from the page is truncated after a few hundred characters: to get a whole file out, put the text, with each line prefixed by its number, into a temporary `<article>` element on the page and read it with the page-text tool (up to about 50 000 characters); then remove the element. Save each file in the workspace under its project path, so the scripts can run on it.
3. To check that a zip is up to date, compare a SHA-256 fingerprint of each file's editor text with the zip's copy, instead of copying the text.
4. Look at the compiled PDF in the preview pane for figures, and at the log badge next to Recompile for warnings.
5. **Do not edit the Overleaf project unless the user asks.** It is usually shared with co-authors. If asked to apply fixes, first ask the user to turn on Track changes, apply only Type A fixes they approved, one at a time, and report what was changed. Never apply Type B changes directly.

## Workflow

1. **Get the text** (see Inputs). Note the draft type, the journal if known, and the English convention.
2. **Run the checks** that fit the input. Treat every hit as a candidate: verify it in context and drop false positives.
   - `python3 scripts/check_style.py <project folder | main.tex | draft.txt>` (add `--cms` for a CMS draft): spelling convention, word usage, acronyms used before or without a definition, figure-reference style, LaTeX typesetting slips, macros defined by the draft.
   - LaTeX only: `python3 scripts/check_bib.py <project>`: missing, duplicate and placeholder references, the same paper under two keys, entries without authors or identifiers.
   - LaTeX only: `python3 scripts/check_source.py <project folder | main.tex>` (give the main file when the folder holds more than one draft): what arXiv would publish with the source (internal notes in comments, commented-out sections, unused files). If anything is found, write one Type B comment "Source files" with the locations and suggest arxiv_latex_cleaner. Do this for every draft headed to arXiv, even when the PDF is clean.
   - PDF only: `python3 scripts/check_refs_pdf.py draft.pdf` (placeholders, the same paper twice). There is no source for the arXiv source check: if the draft is headed to arXiv, add one line to the general comments asking the authors to strip comments and unused files from the source (for example with arxiv_latex_cleaner).
   - Compile (LaTeX), and look at every page image: of the PDF given, or of your compiled PDF.
3. **Read the whole draft** once for meaning before writing comments. Then go section by section:
   - Type A: grammar, clarity, concision, jargon, consistency, formatting of figures, tables and references, and every rule in `references/cms-guidelines-checklist.md` that applies to this draft type.
   - Type B (only in `full` mode): see "What counts as Type B" below.
   - Check every figure against its caption and the text that cites it: panel labels, ranges, colours, numbers quoted in the text.
4. **Write the comments** in the output format below, ordered by location within each type.
5. **Check your own fixes** before delivering:
   - each replacement is grammatical, keeps the meaning (in `language` mode, exactly), and introduces no new guideline violation;
   - each "Original" quote, and each quote in an "Also at" line, is findable verbatim at its location (in LaTeX, character for character: a dropped hyphen counts as a difference): run `python3 scripts/check_quotes.py review.txt <project folder | main.tex | draft.pdf>` and fix every problem it reports (a "location not checked" line means the location has no page, line or `file:line`; make it precise if you can);
   - proposed LaTeX uses only macros the draft defines;
   - no fix points to text that is commented out or removed (for example "see the dataset proposed in Section 6" when that proposal is in a comment block); if the removed text is needed, say so as a Type B comment instead;
   - before asking to drop or weaken a quantitative claim (a significance, an uncertainty, "statistically significant"), check it against the figure or table that supports it. If it may be right, ask how it was computed instead of asking to remove it;
   - before calling two numbers contradictory, check that they refer to the same analysis, selection, observable, luminosity and assumptions. If they come from different studies, the problem is usually presentation (a result shown in no figure, or a difference never explained): say that instead.
6. **Deliver** a plain-text file (CADI and CWR forms accept plain text). Use the file name the user gives; otherwise `<paper-id>_review.txt`. Give a three-line summary in chat: number of Type A, number of Type B, and the two or three issues that matter most.

## What counts as Type B

Everything that is not English, style or formatting: points about what the paper says and how it is built. For example:
- A claim not supported by what is shown, or a number used before it is stated.
- Missing information needed to understand or reproduce the result (selection, background estimate, systematic uncertainty, statistical method, data set, simulation).
- Internal inconsistencies (numbers differing between abstract, text, tables and figures; a symbol defined two ways).
- Abstract that is not self-contained or does not end with the main result (with uncertainties, where relevant). For experimental papers: missing beam type, centre-of-mass energy or integrated luminosity. **[CMS only]** missing CMS (with "Collaboration", "experiment" or "detector") or LHC / CERN LHC.
- Introduction missing motivation or previous results. **[CMS only]** missing the "CERN LHC" first mention.
- A figure or table that is missing, redundant, or does not support the point made in the text (content, not formatting).
- Paper structure: section order, a concept used before it is introduced, material that belongs in another section or an appendix.
- Emphasis: the main result buried, a minor point overstated, wording that claims more (or less) than the analysis shows.
- Additions or removals: text, figures or tables that should be added, cut or moved.
- Conclusions that go beyond the results; a "Conclusions" section that only repeats the paper (should be "Summary").
- Missing essential references (previous measurements, theory predictions, tools used). **[CMS only]** CMS detector paper, trigger paper, Combine if used.
- Reference problems: a missing, wrong, duplicate or placeholder reference ("to appear", "26XX.YYYY") is Type B; the formatting of an entry is Type A.
- Source files: internal notes, commented-out sections or unused files that arXiv would publish with the source.

### Statistical analysis (Type B)

Check that the statistical treatment is **correct and complete**, not only described. You cannot rerun the fit, so judge from what the paper states and from internal consistency. Flag anything a CMS Statistics Committee reviewer would ask about:
- **Method stated and appropriate**: likelihood and test statistic (for example the profile likelihood ratio), CLs or another limit-setting method, asymptotic formulae or toy experiments. Asymptotic formulae need enough events; with very low counts, ask whether toys were checked.
- **Nuisance parameters**: how systematic uncertainties enter (log-normal, shape, profiled), which ones are correlated across bins, channels and years, and how the limited size of simulated samples is handled (for example Barlow–Beeston).
- **Significance and claims**: local versus global significance and the look-elsewhere effect when scanning a mass or parameter; the words "evidence" and "observation" used only at 3 and 5 standard deviations; the expected significance quoted next to the observed one.
- **Limits**: confidence level stated; observed and expected limits with their bands; what the limit applies to (cross section, product of cross section and branching fraction, coupling); the conditions under which other parameters were fixed or profiled.
- **Fit quality**: goodness of fit, post-fit agreement, large pulls or constraints on nuisance parameters, and whether any are discussed.
- **Uncertainties**: statistical and systematic separated where expected; the breakdown adds up (in quadrature, if independent); no double counting; correlations included when results are combined; a dominant uncertainty actually discussed.
- **Numerical consistency**: the same number agrees between abstract, text, tables and figures; central values and uncertainties are plausible against the plots (for example a fitted signal strength against the excess visible in the distribution).
- **Unfolding** (for differential measurements): method, regularization, bias checks, and whether the covariance matrix is provided.
- **EFT interpretations**: whether linear only or linear plus quadratic terms are used; how other Wilson coefficients are treated (fixed to zero or profiled); the range of validity of the effective theory relative to the energies probed.
- **References**: statistical methods cited as recommended by the CMS Statistics Committee **[CMS only]**.

When a point can't be checked from the draft, ask for it as a question ("Please state whether...") rather than claiming an error.

When unsure, ask: is this only about how something is written or laid out? If yes, Type A. If fixing it changes what the paper says, shows or emphasizes, Type B.

Figure **formatting** is Type A: axis labels and units, legend, CMS label, centre-of-mass energy and luminosity on the plot, **[CMS only]** "Preliminary" left in a paper CWR draft, readability in black and white, caption wording (including a caption naming panels or labels that the figure does not show). A caption that disagrees with the figure's content (a different range, sample or number) is Type B.

## Output format

Use this plain-text layout exactly. Locations: `L45` for margin line numbers, `p5, para 2` (with the section number) for a PDF without them, `sections/intro.tex:45` for LaTeX source.

```
Review of <paper-id or title>, draft <version if known>
Draft type: <CMS paper | CMS PAS | other: ...>    Mode: <full | language | format>    English: <american | british>

General comments
<At most five short paragraphs. Overall readability, recurring issues, consistency problems. In language mode, only language-level remarks.>

Type A comments

A1. L45
Original: "<exact quote from the draft>"
Proposed: "<exact replacement>"
Reason: <short reason; cite the guideline section when one applies, e.g. "PubGuidelines: Word usage, 'due to'">

A2. p5, para 2 (Sec. 2.1)        <- PDF without margin numbers
Original: "<exact quote>"
Proposed: "<exact replacement>"
Reason: <short reason>

A3. Throughout
Issue: "uncertainty on" is used 7 times (L88, L120, L301, ...).
Proposed: replace with "uncertainty in" everywhere.
Reason: PubGuidelines: Word usage.

Type B comments

B1. L123-125 (Section 4)
Issue: <one or two sentences saying what is wrong and why it matters>
Suggestion: <what the authors should do; if text can be proposed, give it>
Proposed text: "<exact replacement sentence(s), ready to paste>"
```

Rules for comments:
- **Quote exactly, one passage per "Original" line.** The original must be findable with Ctrl+F. Do not join several fragments with "..." in one quote: write one comment per passage, or a "Throughout" comment with locations. Keep LaTeX in the quote if you are working from source.
- **One issue per comment**, unless the same fix repeats; then group it as a "Throughout" comment listing the lines.
- **Proposed text must be complete**: a full replacement sentence or phrase, not "rephrase this".
- **Additions** (a missing sentence, definition or reference) use `Insert after L<n>: "<text>"`.
- **The same fix at other places with different wording**: add `Also at <location>: "<original>" -> "<replacement>"` lines after `Reason:`, one per place.
- **Keep the authors' voice.** Change only what needs changing. Do not rewrite a correct sentence because you would phrase it differently; that is noise for the authors.
- **Do not invent physics.** If a fix needs information you do not have (a number, a reference), write the sentence with a clearly marked placeholder such as `[REF]` or `[value]`.
- Be polite and neutral, as in a real CWR: "Please clarify...", "We suggest...".

## Reference files

- `references/cms-guidelines-checklist.md`: condensed CMS PubComm guidelines, organized as checks. Read it before step 3.
- `scripts/extract_pdf.py`: PDF to text, with margin line numbers when the draft has them, else page and paragraph.
- `scripts/check_style.py`: mechanical style scan for LaTeX source or extracted PDF text.
- `scripts/check_bib.py`: bibliography check for LaTeX projects.
- `scripts/check_source.py`: what arXiv would publish with the LaTeX source.
- `scripts/latex_files.py`: shared helper (finds compiled files, strips comments); not run directly.
- `scripts/check_quotes.py`: checks that every quote in a review is findable at its location.
- `scripts/check_refs_pdf.py`: reference-list check for PDF-only reviews.
- `BENCHMARK_PROPOSAL.md`: a proposed future benchmark against real CMS reviews (not started); for maintainers, not needed for reviews.
- `tests/`: validation runs of this skill, for its maintainers. A reviewer using the skill never needs to read them, and must not read them during a test run. After any change to a script, run `python3 tests/regression/run_regression.py`.

The guidelines source is the CMS internal twiki page `CMS/Internal/PubGuidelines` (revision of 2026-10-27). If the user points to a newer version or to additional pages (figure guidelines, detector description, WhatCanBeQuoted), read them and let them override the checklist.
