# CMS publication guidelines as review checks

Condensed from the CMS PubComm "Guidelines for Authors" (twiki CMS/Internal/PubGuidelines, r317, 2026-10-27). The guidelines are recommendations; deviations are allowed with good reason, and **clarity wins** in case of doubt. Cite the section name in the Reason line of a comment.

**Scope.** Most rules here are general good practice for scientific English and apply to any draft. Rules marked **[CMS only]** apply only to CMS papers and PASes; skip them for other drafts. For non-CMS drafts, cite the reason in plain terms ("clarity", "consistency", "standard usage") rather than the CMS guideline.

## General style
- Clear, concise English that a non-native speaker can follow. Familiar words, short sentences, few acronyms, all symbols defined.
- Introduce a concept before using it. State the measured numbers before drawing conclusions from them.
- **[CMS only]** Avoid emphasis (italics, bold) in running text.
- **[CMS only]** Do not adapt the draft to a journal's conventions ("Tab. 1" etc.); follow the CMS style.
- **Self-plagiarism**: no verbatim reuse of text from earlier published CMS papers (especially the introduction). Exception: the standard detector description text.

## English convention
- American or British is the authors' choice, but must be **consistent** throughout.
- Prefer "-ize" spellings (normalize, maximize) in both conventions. Exceptions always with s: revise, comprise, compromise.
- "parametrize" or "parameterize": either, but consistent.
- American: "\ie," and "\eg," (comma before and after). British: comma before, none after. Never italic. Use the macros `\ie`, `\eg`, `\etal`; no comma before "et al.".
- American "counterclockwise", British "anticlockwise".
- British vs American: colour/color, centre/center, labelled/labeled, modelled/modeled, programme/program (but "computer program" in both), analyse/analyze, grey/gray, sulphur/sulfur, fulfil/fulfill, sizeable/sizable.
- Avoid words that mean different things across the Atlantic ("quite").

## Voice and tense
- Mix active and passive in the body. **[CMS only]** Abstract and Summary in passive voice.
- Present tense by default; past tense where natural ("The data were collected...").
- Abstract: present tense ("Results are presented"). Summary: present perfect, past, or present.

## Punctuation
- **Serial (Oxford) comma** before "and"/"or" in lists of three or more.
- Semicolons to separate complex list items.
- "which" (nonrestrictive) takes commas; "that" (restrictive) takes none. Flag "which" without a comma used restrictively.
- En dash `--` for ranges ("5--10") and two-person names ("Bose--Einstein"); em dash `---` with no spaces for punctuation.
- No nested parentheses for APS journals: outer ones become square brackets, e.g. "[Eq. (2)]".
- No contractions (it's, don't, can't, let's).
- Avoid ending a sentence with a preposition when it reads clumsily.

## Hyphens
- Default: no hyphen unless it helps. Consider reordering the sentence instead of stacking hyphens ("identification algorithm based on a graph neural network").
- Unhyphenated pairs: b jet, b quark, b tag(ging), Higgs boson, Z/W boson, top quark decays, cross section, standard model, Monte Carlo, phase space region, jet energy scale, heavy ion collisions, invariant mass distribution, $x$ axis.
- Single words: pileup, endcap, nonprompt, nonzero, nonnegligible, nonperturbative, nonresonant, misidentified, multijet, dilepton, diboson, preselection, subleading, readout, cutoff, standalone, pseudorapidity, semileptonic, electroweak (American; British may use "non-").
- Hyphenated: next-to-leading-order calculation (but "calculated to next-to-leading order"), initial-state radiation, final-state radiation, proton-proton collisions, centre-of-mass energy, charged-particle tracks, particle-flow algorithm, signal-to-background ratio, high-\pt jets (but "very high \pt jets"), two-dimensional, data-taking period (but noun "data taking"), b-tagged jet, matrix-element generator, least-squares fit, event-by-event, bin-by-bin, $x$-$y$ plane, anti-\kt algorithm, two-Higgs-doublet model.
- No hyphen after "-ly" adverbs ("highly complex"), for foreign phrases ("a priori"), or when the compound is modified by an adverb ("very well known").
- Suspended hyphen: "initial- and final-state radiation".
- Always hyphenate "non" before an acronym or compound ("non-QCD").

## Common grammar errors
- a/an by sound: "an SM prediction", "a SUSY model", "an hour".
- **[CMS only]** "at the LHC", "at CERN", "at the SPS"; "in CMS" or "in the CMS experiment", never "in the CMS".
- **Never start a sentence with an acronym, symbol or numeral.**
- "allows to do" is wrong: "allows X to be done" or "allows the use of". Same for permits, facilitates.
- "due to" only where "caused by" fits; otherwise "because of".
- "evidence", "information", "performance", "significance" take no plural s.
- "associated to" is wrong: "associated with" or "assigned to".
- "its" (possessive) vs "it's" (contraction, not allowed).

## Numbers
- Words for integers up to ten, numerals otherwise; numerals always with units, arithmetic ("a factor of 2", "3 standard deviations"), section/figure numbers, and numbers as nouns. Consistent use of numerals for all counts is also acceptable.
- Spell out a number that starts a sentence, or reword.
- Decimal point, never decimal comma. Thin space `\,` in numbers with five or more digits ("36\,000"), none for four digits ("2048").
- Scientific notation with `\times`, never `\cdot`. Products like $\mathcal{B}\sigma$ without any operator.
- Percent with uncertainty: "$(94.3 \pm 1.3)\%$". No space before %. Ranges: "2--3\%", "ranging from 30 to 40\%", "in the 30--40\% range"; never "from 30--40\%" or "between 30--40\%".
- Inequalities fully in math mode: "$\pt > 200\GeV$". Unary operators in braces: "${>}60\GeV$", "${\approx}4$".
- Do not use $\leq$/$=$ at bin edges of continuous variables; write $0.6 < \abs{y} < 1.2$.
- No meaningless trailing zeros in bin edges ("$\abs{y} < 1.5$", not 1.50). Symmetric ranges as $\abs{y} < 1.2$.
- Unit written once in a range: "$5.23 < m < 5.33\GeV$". Add "events" or "candidates" to counts.
- **Significant digits**: at most two significant digits on uncertainties; central value and all uncertainties to the same decimal place. Negligible uncertainty is stated as negligible, not quoted. Labels "(stat)" and "(syst)", no period.

## Acronyms
- **[CMS only]** CMS and LHC need no definition. First mention in the text: "the CERN LHC" or "the LHC at CERN" (in the introduction). Abstract: "LHC" or "CERN LHC".
- Define on first use, lowercase expansion unless proper noun: "standard model (SM)", "Monte Carlo (MC)".
- Define only if used at least three times in the text. Define separately in abstract (only if used twice more there) and in the Summary (only if used twice more there).
- No acronyms in the title unless widely known. No periods in acronyms ("CL", "dof"). "pdf" for probability density, "PDF" for parton distribution function.
- **[CMS only]** Define software-package acronyms or cite them; use the generator macros (`\MADGRAPH`, `\PYTHIA`, `\GEANTfour`).
- Do not mix plural forms inconsistently ("PDFs" fine after "parton distribution functions (PDFs)").

## Symbols, units, particle names
- **[CMS only]** Particle names with penname macros (`\PW`, `\PZ`, `\PH`, `\PGm`, `\Pe`, `\PQt`, `\PQb`, `\Pp\Pp` in math mode for pairs).
- Text-like sub/superscripts in roman via `\text{}`: $p_{\text{T}}$, $m_{\text{vis}}$. Indices in italic.
- **[CMS only]** Mass as $m_{\PW}$. Branching fraction $\mathcal{B}$. Missing transverse momentum `\ptvecmiss` and magnitude `\ptmiss`, must be defined; never "missing transverse energy", never slashed $E_T$.
- **[CMS only]** No need to define $x,y,z$, $\theta$, $\phi$, $\eta$, $\pt$, rapidity $y$ (cite the detector paper). Angles in radians unless stated.
- Use $\sigma$ for standard deviation only if defined, and then not also for cross section. Prefer "standard deviations" in words. Avoid one symbol for two things ($\mu$ for muon and signal strength).
- Units in roman, quantities in italic; use `\GeV`, `\TeV`, `\fbinv`, `\unit{mm}`. Natural units preferred; whichever choice, consistent including figures.
- Inline fractions with "/", not `\frac`.
- $\approx$ for "approximately"; $\sim$ only for "goes as".
- "center-of-mass energy" or $\sqrt{s}$, not both together. In a title, "at $\sqrt{s} = 13\TeV$".
- Symbol right after its noun needs no commas ("the transverse momentum \pt of the muon").
- Symmetry groups like $\mathcal{SU}(2)$ in calligraphic type. Celsius with degree sign; kelvin without.
- MC parameters: math mode for meaning ($q_{\text{cut}}$), `\texttt` for code names.
- **[CMS only]** Use $\sigma_{\eta\eta}$ for the ECAL shower-shape variable, never $\sigma_{i\eta i\eta}$.

## Word usage and jargon (high-frequency CWR comments)
| Avoid | Use |
|---|---|
| actual (meaning current) | current, existing |
| excellent / very good agreement | agreement, good agreement, or a quantitative statement |
| antitop quark | top antiquark |
| beamspot | interaction point, beam axis, luminous region (or define) |
| charged tracks | charged-particle tracks |
| get rid of, colloquial verbs | remove, reject |
| convoluted | convolved |
| the data is | the data are |
| dataset and data set mixed | one form, consistently |
| discriminator | discriminant |
| fake lepton, fake rate | misidentified hadron, misidentification rate, nonprompt lepton |
| Higgs mass, Higgs production | Higgs boson mass, Higgs boson production |
| the kinematics were varied | the kinematic variables were varied |
| Monte Carlo events, tuned the Monte Carlo | simulated events, tuned the Monte Carlo program |
| cuts, cut on | selection criteria, require |
| pileup (undefined) | define at first use |
| QCD events (undefined) | define: "events composed uniquely of jets produced through the strong interaction, referred to as QCD multijet events" |
| Run 2 in title or abstract | describe the data set (years, energy, luminosity) |
| sensible | sensitive |
| statistics (meaning data size) | larger event sample, statistical precision |
| stop, sbottom | top squark, bottom squark |
| systematics | systematic uncertainties |
| the tau, taus | tau lepton(s), or `\PGt` alongside `\Pe`, `\PGm` |
| top tagging, Higgs tagging | top quark tagging, Higgs boson tagging (or define t tagging) |
| uncertainty on | uncertainty in |
| error (meaning uncertainty), error matrix | uncertainty, covariance matrix ("error bars" acceptable) |
| measurement of X production | measurement of the X production cross section / properties |
| cross section times branching fraction | the product of the cross section and branching fraction, $\mathcal{B}\sigma$ |
| a 95% CL | 95% CL (or "the 95% CL") |
| Standard Model | standard model **[CMS only]**; elsewhere either form, used consistently |
| charm, charm mass | charm quark, charm quark mass (or c quark) |

## Cross-references
- "Figure 3" at sentence start, "Fig. 3" elsewhere (**[CMS only]**; in other drafts, flag only inconsistent use); "Equation (1)" / "Eq. (1)"; "Table", "Section", "Appendix" always spelled out. Plurals "Figs.", "Eqs.".
- Lowercase when no number: "the following section".
- Non-breaking space: `Fig.~\ref{}`, `Eq.~(\ref{})`, `~\cite{}`.
- Subplots: "Fig. 1 (left)" or "(upper)"/"(lower)" (avoid "top"/"bottom" when quarks are discussed).
- In figures and tables, sentence case labels ("Prompt leptons").

## Title, abstract, headings
- Title: concise, words rather than symbols, no undefined symbols, sentence case. **[CMS only]** no "CMS" (except detector papers), no "LHC", no "Run 2", no luminosity.
- Abstract: self-contained, ends with main results, quantitative where possible; experiment, accelerator, beams, energy, luminosity; all symbols defined. **Maximum 200 words**; PRL 600 characters (~100 words).
- Section headings: sentence case, at most four levels, no leading article except before an acronym or symbol ("The CMS detector"). Final section "Summary" unless it adds discussion ("Conclusions").

## Figures and tables
- Captions: below figures, above tables (`\topcaption`). No analysis description only in a caption; caption info should also be in the text (curve descriptions are fine in captions).
- Placed after first mention, as close as possible.
- Axes labelled with units; "Events / 50 MeV" for fixed bins; "< Events / GeV >" for rescaled variable bins, "Events / bin" otherwise.
- Horizontal bars only for variable bin widths (or consistently), explained in caption. Legend markers match the plot.
- **[CMS only]** CMS label, $\sqrt{s}$ and luminosity on data figures; no "Preliminary" in paper CWR drafts (keep in PAS).
- Readable in black and white (line styles, markers). Vector graphics. **[CMS only]** Subfigure labels embedded in the plot PDFs, not added with LaTeX.
- Figures sized for one or two journal columns; compact tables, minimal rules.
- Poisson (Garwood) asymmetric error bars for small counts.

## Footnotes, appendices
- Footnotes only in exceptional cases; move content into the text or drop it.
- Prefer results in the body; appendix only for many similar figures or tables, approved by ARC and conveners.

## References
- No internal CMS notes, ANs or talks; no web pages as sole reference; no "private communication" unless vital.
- Cite journal versions with DOI; include arXiv numbers. Up to 15 authors listed, otherwise first author "and others"; collaboration in the COLLABORATION field as "CMS".
- **[CMS only]** Cite: CMS detector paper, CMS trigger paper (for collider data), Combine (if used), generators as their authors request, PDF sets and LHAPDF, Statistics Committee recommended references for statistical methods.
- References extensively cover previous measurements (LHC, Tevatron) and relevant theory predictions.
- **[CMS only]** BibTeX: protect capitals with braces ({LHC}), no braces around whole title, series letter in journal name ("Phys. Rev. D"), first page only, no issue or month, JHEP two-digit volume and three-digit article numbers.

## Acknowledgements
- **[CMS only]** Not required in CWR or final-reading drafts; the Publications Office inserts the latest version.

## Lessons from validation runs
- Check every caption against its figure: ranges, samples, panel labels, colours and numbers quoted in the text (found only by looking at the page images).
- Check claims of the form "all", "only", "first", "order of magnitude": the draft often says something weaker elsewhere.
- Text promised by the introduction or abstract (a roadmap, conclusions, a proposal) must exist in the compiled paper, not only in comments.
- Read the compiled text, not only the source: a stray brace or comment can drop or garble words in the output. Missing or garbled output text is Type A. Text split around a figure is normal float placement, not a missing word.
- Before calling two numbers inconsistent, check that they come from the same analysis and assumptions.
