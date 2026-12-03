---
name: cms-paper-review
description: Review a paper draft (PDF or LaTeX) in "CMS style review" — Type A comments for English, style and formatting (including figures) and Type B comments for everything else, each with an exact, copy-pasteable fix. Works on CMS papers and on any similar scientific draft (other collaborations, phenomenology, proceedings, theses). Use when the user asks to review, polish, proofread or comment on a draft. Supports a "language only" mode that leaves the content alone.
---

# Paper review in CMS style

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
- `--max-a=N` (cap on Type A comments; default no cap, but merge repeated identical issues into one comment).

## Inputs

- **PDF draft** (most common). Extract text with page and line numbers: `python3 scripts/extract_pdf.py draft.pdf > draft.txt`. CMS drafts print line numbers in the margin; the script keeps them, so quote those line numbers in comments. If no line numbers are found, cite page and paragraph instead.
- **LaTeX source** (if the user also gives the `.tex`, prefer it). Then write fixes as LaTeX, using the macros the draft already defines; for CMS drafts, the CMS macros (`\GeV`, `\pt`, `\ptmiss`, `\PW`, `\ie`, `\eg`, `\etal`, `\fbinv`, `~\cite`, `Fig.~\ref`).
- Look at the PDF pages as images when you need to judge figures, captions, axis labels or tables.
- **Overleaf project open in Chrome** (when you can drive the user's browser):
  1. Read the LaTeX source, not the rendered page. Overleaf's editor only keeps the visible lines in the page, so copying the page text gives a fragment. Instead, open each `.tex` file in the editor's file tree and read the whole file from the editor with JavaScript: `document.querySelector('.cm-content').cmView.view.state.doc.toString()`. If that fails (Overleaf changes its editor from time to time), fall back to asking the user to download the source as a zip (Menu → Download → Source) or the compiled PDF, and attach it.
  2. Save each file's text to the workspace and run `scripts/check_style.py` on it. Cite locations as `file.tex:line` from the editor's line numbers. If the user wants margin line numbers from the compiled PDF instead, ask for the PDF.
  3. To judge figures, look at the compiled PDF in the Overleaf preview pane (screenshots), page by page.
  4. **Do not edit the Overleaf project unless the user asks.** It is usually shared with co-authors. If asked to apply fixes, first ask the user to turn on Track changes (Review → Track changes), apply only Type A fixes they approved, one at a time, and report what was changed. Never apply Type B changes directly.
  5. Deliver the review file as usual.

## Workflow

1. **Extract** the text (step above). Note the paper type (PAPER or PAS), the journal if known, and the English convention.
2. **Run the mechanical check**: `python3 scripts/check_style.py draft.txt`. It flags common guideline violations with line numbers. Treat its output as candidates: verify each in context, drop false positives, and write proper comments for the real ones.
3. **Read the whole draft** once for meaning before writing comments. Then go section by section:
   - Type A: grammar, clarity, concision, jargon, consistency, formatting of figures, tables and references, and every rule in `references/cms-guidelines-checklist.md`.
   - Type B (only in `full` mode): see "What counts as Type B" below.
4. **Write the comments** in the output format below, ordered by line number within each type.
5. **Check your own fixes** before delivering: each replacement must be grammatical, must keep the meaning (in `language` mode, exactly), must not introduce a new guideline violation, and must quote the original text exactly so the authors can find it with search.
6. **Deliver** a plain-text file `<paper-id>_review.txt` (CADI and CWR forms accept plain text) and give a three-line summary in chat: number of Type A, number of Type B, and the two or three issues that matter most.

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

Figure **formatting** is Type A: axis labels and units, legend, CMS label, centre-of-mass energy and luminosity on the plot, **[CMS only]** "Preliminary" left in a paper CWR draft, readability in black and white, caption wording.

## Output format

Use this plain-text layout exactly. Line numbers are the draft's margin numbers.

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

A2. Throughout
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
- **Quote exactly.** The original must be findable with Ctrl+F. Keep LaTeX in the quote if you are working from source.
- **One issue per comment**, unless the same fix repeats; then group it as a "Throughout" comment listing the lines.
- **Proposed text must be complete**: a full replacement sentence or phrase, not "rephrase this".
- **Additions** (a missing sentence, definition or reference) use `Insert after L<n>: "<text>"`.
- **Keep the authors' voice.** Change only what needs changing. Do not rewrite a correct sentence because you would phrase it differently; that is noise for the authors.
- **Do not invent physics.** If a fix needs information you do not have (a number, a reference), write the sentence with a clearly marked placeholder such as `[REF]` or `[value]`.
- Be polite and neutral, as in a real CWR: "Please clarify...", "We suggest...".

## Reference files

- `references/cms-guidelines-checklist.md`: condensed CMS PubComm guidelines, organized as checks. Read it before step 3.
- `scripts/check_style.py`: mechanical scan for common violations.
- `scripts/extract_pdf.py`: PDF to text with page and margin line numbers.

The guidelines source is the CMS internal twiki page `CMS/Internal/PubGuidelines` (revision of 2026-10-27). If the user points to a newer version or to additional pages (figure guidelines, detector description, WhatCanBeQuoted), read them and let them override the checklist.
