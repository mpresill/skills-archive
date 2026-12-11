#!/usr/bin/env python3
"""Mechanical scan of a paper draft for common style problems.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage:
  python3 check_style.py <project folder | main.tex>      LaTeX source (follows \\input, skips comments)
  python3 check_style.py draft.txt                         text from extract_pdf.py
  add --cms for a CMS draft (also runs the [CMS only] word checks)

Every hit is a CANDIDATE: read it in context and drop false positives before
writing a comment. Output is grouped by check, at most 25 locations per check.
"""
import os
import re
import sys
from collections import defaultdict, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_files import find_main, included_files, read, rel, strip_comments  # noqa: E402

CAP = 25

# (pattern, message, flags). Word-usage checks valid for any scientific English.
GENERAL = [
    (r"\ballows? to\b|\bpermits? to\b|\benables? to\b", "'allows to' is ungrammatical: 'allows X to be ...' / 'allows the use of'"),
    (r"\bassociated to\b", "'associated to' -> 'associated with' or 'assigned to'"),
    (r"\buncertaint(?:y|ies) on\b", "'uncertainty on' -> 'uncertainty in'"),
    (r"(?<!from )(?<!of )(?<!with )\b(?:the|these|our|simulated|collision|LHC) data (?:is|was|has)\b", "'data' is plural: 'the data are/were/have'"),
    (r"\bconvoluted\b", "'convoluted' -> 'convolved'"),
    (r"\bin order to\b", "concision: 'in order to' -> 'to'"),
    (r"\b(?:very good|excellent|perfect|remarkable) agreement\b", "overstated agreement: 'good agreement' or quantify"),
    (r"\b(?:get rid of|lots of|a lot of|basically|brand-new)\b", "colloquial wording"),
    (r"\b(?:it's|don't|doesn't|can't|won't|isn't|aren't|let's|wasn't|weren't)\b", "no contractions"),
    (r"\b(?:cross sections? times branching)", "-> 'the product of the cross section and branching fraction'"),
    (r"\bsystematics\b", "'systematics' -> 'systematic uncertainties'"),
    (r"\bas the one\b", "'as the one' -> 'such as the one'"),
]
CMS_ONLY = [
    (r"\bdue to\b", "[CMS] 'due to' only where 'caused by' fits; else 'because of'"),
    (r"\b(?:statistical|systematic|total) errors?\b|\berror matrix\b", "[CMS] 'error' meaning uncertainty -> 'uncertainty'"),
    (r"\bfake(?:s| rate| leptons?)?\b", "[CMS] 'fake' -> misidentified / nonprompt"),
    (r"\bcuts?\b|\bcut on\b", "[CMS] 'cut' -> selection criterion / requirement"),
    (r"\bstatistics\b", "[CMS] 'statistics' (amount of data) -> 'event sample' / 'statistical precision'"),
    (r"\bMonte Carlo (?:events|samples?)\b", "[CMS] 'simulated events', not 'Monte Carlo events'"),
    (r"\bHiggs (?:mass|production|decays?)\b", "[CMS] 'Higgs boson mass/production/decays'"),
    (r"\bmissing transverse energy\b", "[CMS] 'missing transverse momentum' (\\ptmiss)"),
    (r"(?-i:\bStandard Model\b)", "[CMS] 'standard model' in lower case"),
    (r"\bin the CMS\b(?! (?:experiment|detector|Collaboration|collaboration))", "[CMS] 'in CMS' or 'in the CMS experiment'"),
]
LATEX_ONLY = [
    (r"Fig~\\ref|Fig\s+\\ref|Eq~\\ref|Eq~\(", "missing period: 'Fig.~\\ref', 'Eq.~(\\ref'"),
    (r"(?:Figure|Fig\.|Section|Table|Eq\.)\s+~", "space before '~' defeats the tie"),
    (r"(?:Figure|Fig\.|Section|Table)\s\\ref", "missing '~' before \\ref"),
    (r"\$\s*\d+\s*x\s*\d+\s*\$", "use \\times, not x, in '$3x3$'"),
    (r"\\emph\{\s*(?:i\.e\.|e\.g\.|et al\.)\s*\}", "'i.e.', 'e.g.', 'et al.' are not italic"),
    (r"\$\\sim\s*\$?\s*\d|\$\\sim\s*\d", "'\\sim' means 'goes as'; use '\\approx' for 'approximately'"),
    (r"\\cite\s+\{", "space between \\cite and its argument"),
    (r"\\mathrm\{log\}|\\rm\s*log\b|\\mathrm\{exp\}", "use the operators \\log, \\exp"),
    (r"\{\\textsc\s|\{\\textbf\s|\{\\textit\s", "'{\\textsc X}' applies to one letter: use '\\textsc{X}' or '{\\sc X}'"),
    (r"\b(?:Two|Three|two|three) dimensional\b", "hyphenate the adjective: 'two-dimensional'"),
    (r"[\u2011\u00ad]", "non-breaking or soft hyphen character: change to a plain '-' only if the compile log or PDF shows a missing glyph"),
    (r"\\cite\{[^}]*\}\(", "no space between a citation and '('"),
]
A_AN = re.compile(r"\b(a)\s+((?:NLO|NNLO|LO|SM|MC|ML|NN|RNN|LHC|LEP|HL-LHC|FCC|SMEFT|EFT|MLP|R&D|S[A-Z]{1,4}|[AEFHILMNORSX][A-Z0-9]{1,5}))\b"), \
       re.compile(r"\b(an)\s+((?:[BCDGJKPQTUVWYZ][A-Z0-9]{1,5}))\b")
ACRONYM = re.compile(r"(?<![\\\w{])([A-Z][A-Z0-9]{1,5})(s?)(?![\w}])")
KNOWN = set("LHC CMS ATLAS CERN LEP LHCb ALICE GeV TeV MeV PDF II III IV OK US EU UK MC NN".split())
SPELLING = [  # (British stem, American stem)
    ("organis", "organiz"), ("normalis", "normaliz"), ("polaris", "polariz"), ("optimis", "optimiz"),
    ("maximis", "maximiz"), ("minimis", "minimiz"), ("parametris", "parametriz"), ("parameteris", "parameteriz"),
    ("characteris", "characteriz"), ("utilis", "utiliz"), ("generalis", "generaliz"), ("recognis", "recogniz"),
    ("realis", "realiz"), ("emphasise", "emphasize"), ("standardis", "standardiz"), ("summaris", "summariz"),
    ("modelling", "modeling"), ("modelled", "modeled"), ("labelled", "labeled"), ("labelling", "labeling"),
    ("colour", "color"), ("centre", "center"), ("behaviour", "behavior"), ("flavour", "flavor"),
    ("analyse", "analyze"), ("favour", "favor"), ("programme", "program\\b"), ("fibre", "fiber"),
]


def units_latex(target):
    main = find_main(target)
    files = included_files(main)
    units = []  # (location, line text)
    for f in files:
        text = strip_comments(read(f))
        in_ack = False
        for i, line in enumerate(text.split("\n"), start=1):
            # skip the acknowledgements only (funding agencies and grant codes are not the paper's
            # acronyms); appendices and later sections are checked
            if re.search(r"\\section\*?\{Acknowledg|\\acknowledg(?:e)?ments\b|\\begin\{acknowledg", line):
                in_ack = True
                continue
            if in_ack:
                if re.search(r"\\end\{acknowledg", line):
                    in_ack = False
                    continue
                if not re.search(r"\\(?:section|chapter|appendix|part)\b", line):
                    continue
                in_ack = False
            if re.search(r"\\(?:usepackage|documentclass|hypersetup|newcommand|renewcommand|def)\b", line):
                continue
            if line.strip():
                units.append((f"{rel(f, main)}:{i}", line))
    macros = re.findall(r"\\(?:re)?newcommand\*?\s*\{?\\([A-Za-z]+)\}?", strip_comments(read(main)))
    return units, macros, True


def units_text(target):
    units = []
    loc = re.compile(r"^\[([^\]]+)\]\s?")
    lines = read(target).split("\n")
    start = next((i for i, l in enumerate(lines) if re.search(r"\]\s*Abstract\b", l)), 0)
    skip = False  # inside the acknowledgements or the reference list
    for i, line in enumerate(lines[start:], start=start + 1):
        if "figure text]" in line:
            continue  # axis labels and legends
        m = loc.match(line)
        rest = line[m.end():].strip() if m else line
        if re.search(r"\]\s*(?:\d+\s+)?Acknowledg", line):
            skip = True  # funding agencies and grant codes are not the paper's acronyms
            continue
        if m and re.match(r"(?:\d+\s+)?(?:References|Bibliography)(?:\s*$|\s+\[1\])", rest):
            skip = True  # the reference list quotes other papers' titles
            continue
        if skip:
            # an appendix after the acknowledgements or the references is checked again
            if m and "heading" in m.group(1) and re.match(r"(?:Appendix\b|[A-Z](?:\.\d+)*\.?\s+[A-Z])", rest):
                skip = False
            # with margin line numbers there are no heading labels ("[p9 L310] A Extra"): accept a short
            # line "Appendix ..." or "A Title" / "A.1 Title"; the stricter pattern (no dot after a single
            # letter) keeps reference lines such as "J. Smith, ..." skipped
            elif (m and re.search(r"\bL\d+$", m.group(1)) and len(rest.split()) <= 10
                  and not rest.rstrip().endswith((".", ","))
                  and re.match(r"(?:Appendix\b|[A-Z](?:\.\d+)*\s+[A-Z][a-z])", rest)):
                skip = False
            else:
                continue
        if m:
            units.append((m.group(1), rest))
        elif line.strip() and not line.startswith("#"):
            units.append((f"line{i}", line))
    return units, [], False


def snippet(text, m):
    return text[max(0, m.start() - 35): m.end() + 35].replace("\n", " ").strip()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cms = "--cms" in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    target = args[0]
    is_latex = os.path.isdir(target) or target.endswith(".tex")
    units, macros, latex = units_latex(target) if is_latex else units_text(target)

    hits = OrderedDict()
    rules = [(p, m, re.I) for p, m in GENERAL + (CMS_ONLY if cms else [])] + \
            [(p, m, 0) for p, m in (LATEX_ONLY if latex else [])]
    for pat, msg, flags in rules:
        rx = re.compile(pat, flags)
        for where, line in units:
            for m in rx.finditer(line):
                hits.setdefault(msg, []).append((where, snippet(line, m)))
    for rx in A_AN:
        for where, line in units:
            for m in rx.finditer(line):
                hits.setdefault("article before an acronym: chosen by sound ('an NLO', 'a DNN')", []).append((where, snippet(line, m)))

    # Absolute-value bars typed outside math mode: "|$x$|".
    if latex:
        for where, line in units:
            masked = re.sub(r"\$[^$]*\$", lambda m: "\x00" * len(m.group(0)), line)
            for m in re.finditer(r"\|\s*\x00+\s*\|", masked):
                hits.setdefault("absolute-value bars outside math mode: write '$|...|$'", []).append((where, snippet(line, m)))

    # Spelling convention: report the minority form of each pair.
    brit, amer = defaultdict(list), defaultdict(list)
    for where, line in units:
        low = re.sub(r"\\(?:includegraphics|label|ref|eqref|cite[a-z]*|url|href|input|include)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", line)
        low = re.sub(r"\\[A-Za-z]+", " ", low).lower()
        for b, a in SPELLING:
            for m in re.finditer(r"\b" + b + r"\w*", low):
                brit[b].append((where, m.group(0)))
            for m in re.finditer(r"\b" + a + r"\w*", low):
                amer[a].append((where, m.group(0)))
    nb, na = sum(map(len, brit.values())), sum(map(len, amer.values()))
    minority = amer if nb >= na else brit
    convention = "British (-ise, -our, -lled)" if nb >= na else "American (-ize, -or, -led)"

    # Compounds written both with and without a hyphen ("semi-leptonic" / "semileptonic").
    words = defaultdict(list)
    for where, line in units:
        plain = re.sub(r"\\[A-Za-z]+|\$[^$]*\$|\{[^}]*\}", " ", line) if latex else line
        for w in re.findall(r"\b[a-z]+(?:-[a-z]+)?\b", plain.lower()):
            words[w].append(where)
    for w in [w for w in words if "-" in w]:
        joined = w.replace("-", "")
        if joined in words and len(joined) > 6:
            hits.setdefault("same word with and without a hyphen: choose one", []).append(
                (words[w][0], f"'{w}' x{len(words[w])} vs '{joined}' x{len(words[joined])} (first at {words[joined][0]})"))

    # Figure references in the middle of a sentence (LaTeX only).
    if latex:
        for where, line in units:
            for m in re.finditer(r"(?<![.!?]\s)(?<![.!?])\s(Figure~?\s*\\ref)", line):
                before = line[:m.start()].rstrip()
                if before and not before.endswith((".", "!", "?", ":")):
                    hits.setdefault("'Figure~\\ref' in mid-sentence: 'Fig.~\\ref' (check the draft's own convention)", []).append((where, snippet(line, m)))

    # Acronyms: first use vs definition "(ACR)".
    first_use, defined_at = OrderedDict(), {}
    for idx, (where, line) in enumerate(units):
        clean = re.sub(r"\\[A-Za-z]+(\[[^\]]*\])?(\{[^}]*\})?", " ", line) if latex else line
        clean = re.sub(r"\$[^$]*\$", " ", clean)
        for m in re.finditer(r"\(([A-Z][A-Za-z0-9-]{1,8}?)s?\)", line):
            defined_at.setdefault(m.group(1), (idx, where))
        for m in ACRONYM.finditer(clean):
            acr = m.group(1)
            around = clean[max(0, m.start() - 2):m.end() + 2]
            if re.search(r"[A-Z]-" + re.escape(acr) + r"|" + re.escape(acr) + r"-[A-Z]", around):
                continue  # part of a hyphenated name such as POWHEG-BOX-RES
            if acr in KNOWN or len(set(acr)) == 1:
                continue
            first_use.setdefault(acr, (idx, where))
    undefined, late = [], []
    for acr, (idx, where) in first_use.items():
        if acr not in defined_at:
            undefined.append((where, acr))
        elif defined_at[acr][0] > idx:
            late.append((where, f"{acr} (defined later at {defined_at[acr][1]})"))

    unused = [m for m in macros if latex and not any(re.search(r"\\" + m + r"(?![A-Za-z])", l) for w, l in units
                                                      if not re.search(r"newcommand", l))]

    print(f"Draft: {target}  ({'LaTeX source' if latex else 'extracted text'}, {len(units)} lines scanned, comments skipped)")
    print(f"Spelling convention by majority: {convention}  ({nb} British vs {na} American forms)")
    if minority:
        print("== Minority spellings (make consistent):")
        for stem, items in sorted(minority.items(), key=lambda kv: -len(kv[1])):
            locs = ", ".join(w for w, _ in items[:12]) + (" ..." if len(items) > 12 else "")
            print(f"   {items[0][1]} x{len(items)}: {locs}")
        print()
    for msg, items in hits.items():
        print(f"== {msg}  [{len(items)}]")
        for where, snip in items[:CAP]:
            print(f"   {where}: ...{snip}...")
        if len(items) > CAP:
            print(f"   ... {len(items) - CAP} more")
        print()
    if undefined:
        print(f"== Acronyms never defined as '... (ACR)' [{len(undefined)}] (check: well-known ones need no definition)")
        print("   " + "; ".join(f"{a} first at {w}" for w, a in undefined[:60]))
        print()
    if late:
        print(f"== Acronyms used before their definition [{len(late)}]")
        for where, txt in late[:CAP]:
            print(f"   {where}: {txt}")
        print()
    if unused:
        print(f"== Macros defined in the main file but never used [{len(unused)}]: " + ", ".join("\\" + m for m in unused))
        print("   (proposed fixes may only use macros the draft defines)")
        print()
    if macros:
        print("Macros defined by the draft: " + " ".join("\\" + m for m in macros))


if __name__ == "__main__":
    main()
