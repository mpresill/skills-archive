#!/usr/bin/env python3
"""Mechanical scan of a CMS draft for common PubComm guideline violations.

Usage: python3 check_style.py draft.txt   (output of extract_pdf.py, or a .tex file)

Every hit is a CANDIDATE. The reviewer must read the context and drop
false positives before turning a hit into a Type A comment.
"""
import re
import sys
from collections import defaultdict

# (pattern, message). Patterns are case-insensitive unless they start with (?-i).
RULES = [
    (r"\bdue to\b", "'due to' only where 'caused by' fits; otherwise 'because of'"),
    (r"\ballows? to\b|\bpermits? to\b|\bfacilitates? to\b", "'allows to' is ungrammatical: 'allows X to be ...' or 'allows the use of'"),
    (r"\bassociated to\b", "'associated to' -> 'associated with' or 'assigned to'"),
    (r"\buncertaint(y|ies) on\b", "'uncertainty on' -> 'uncertainty in'"),
    (r"\b(statistical|systematic|relative|total) errors?\b|\berror matrix\b|\berrors? on\b", "'error' meaning uncertainty -> 'uncertainty' (error bars are acceptable)"),
    (r"\bsystematics\b", "'systematics' -> 'systematic uncertainties'"),
    (r"\bdata (is|was|has)\b", "'data' is plural: 'the data are/were/have'"),
    (r"\bfake(s| rate| leptons?)?\b", "'fake' is slang: misidentified / nonprompt / misidentification rate"),
    (r"\bcuts?\b|\bcut on\b|\bcut-based\b", "'cut' is jargon: selection criteria / requirement / require"),
    (r"\bstatistics\b", "'statistics' meaning amount of data -> 'event sample' / 'statistical precision'"),
    (r"\bMonte Carlo (events|samples?)\b|\bthe Monte Carlo\b", "'Monte Carlo' is an adjective: 'simulated events', 'the Monte Carlo program'"),
    (r"\bHiggs (mass|production|decays?|tagging)\b", "'Higgs' is a modifier: 'Higgs boson mass/production/decays'"),
    (r"\btop (tagging|tagger|mass)\b", "'top' is a modifier: 'top quark tagging/mass'"),
    (r"\bantitop\b", "'antitop quark' -> 'top antiquark'"),
    (r"\b(stop|sbottom)s?\b", "'stop/sbottom' -> 'top squark/bottom squark'"),
    (r"\bmissing transverse energy\b|\bMET\b|E_?\{?T\}?\^?\{?miss", "use 'missing transverse momentum' and \\ptmiss"),
    (r"\bcharged tracks?\b", "'charged tracks' -> 'charged-particle tracks'"),
    (r"\bbeam ?spot\b", "'beamspot' is jargon: interaction point / luminous region, or define"),
    (r"\bconvoluted\b", "'convoluted' -> 'convolved'"),
    (r"\bdiscriminator\b", "'discriminator' -> 'discriminant'"),
    (r"\bsensible\b", "check: 'sensible' (French false friend) -> 'sensitive'?"),
    (r"\bactual(ly)?\b", "check: 'actual' (false friend of actuel/aktuell) -> 'current/existing'?"),
    (r"\bkinematics (was|were|is|are)\b", "'kinematics' -> 'kinematic variables'"),
    (r"\b(very good|excellent|perfect|remarkable) agreement\b", "overstated agreement: 'agreement' / 'good agreement' / quantify"),
    (r"\bvery (good|poor|well)\b", "'very' is discouraged in characterizations"),
    (r"\bget rid of\b|\bgets? rid\b|\blots of\b|\ba lot of\b|\bbasically\b", "colloquial expression"),
    (r"\b(it's|don't|doesn't|can't|won't|isn't|aren't|let's|wasn't|weren't|shouldn't|couldn't)\b", "no contractions"),
    (r"(?-i)\bStandard Model\b", "'standard model' is not capitalized"),
    (r"\ba (95|90|68)\s*\\?%\s*CL\b|\ba (95|90|68)% confidence", "'a 95% CL' -> '95% CL' or 'the 95% CL'"),
    (r"cross sections? times branching", "-> 'the product of the cross section and branching fraction'"),
    (r"\bRun[ -]?(1|2|3|I|II|III)\b", "'Run 2' jargon: not in title/abstract; define in text"),
    (r"\b(ranging|range) from \d+(\.\d+)?\s*(--|–|-)\s*\d", "'ranging from 30--40%' -> 'ranging from 30 to 40%'"),
    (r"\bbetween \d+(\.\d+)?\s*(--|–)\s*\d", "'between 30--40%' -> 'between 30 and 40%'"),
    (r"\d\s+\\?%", "no space before %"),
    (r"\d,\d{3}\b", "use a thin space, not a comma, as thousands separator (36\\,000)"),
    (r"\\cdot\s*10\^|·\s*10", "scientific notation uses \\times, not \\cdot"),
    (r"\(stat\.\)|\(syst\.\)|\(stat\.|\(syst\.", "write (stat) and (syst) without a period"),
    (r"\bd\.o\.f\.?", "use 'dof' without periods"),
    (r"\bi\.e\.[^,]|\be\.g\.[^,]", "check i.e./e.g. punctuation for the chosen English (American: comma after)"),
    (r"(?-i)\bConclusions?\b", "final section should be 'Summary' unless it adds new discussion"),
    (r"\bin the CMS\b(?! (experiment|detector|Collaboration|collaboration))", "'in the CMS' -> 'in CMS' or 'in the CMS experiment'"),
    (r"\bat LHC\b|\bthe CERN\b", "'at the LHC', 'at CERN'"),
    (r"\bdataset\b", "check consistency: 'dataset' vs 'data set' (one form only)"),
    (r"(?-i)\bTab\.\s*\d|\bSec\.\s*\d|\bSect\.\s*\d", "write 'Table', 'Section' in full"),
    (r"(?-i)(^|[.!?]\s+)Fig\.\s*\d|(^|[.!?]\s+)Eq\.\s*\(", "sentence start: 'Figure'/'Equation' in full"),
    (r"(?-i)(^|[.!?]\s+)(\d|[A-Z]{2,}\b)", "possible sentence starting with a numeral or acronym"),
    (r"\bin order to\b", "concision: 'in order to' -> 'to'"),
    (r"\bthe tau\b|\btaus\b", "'tau' -> 'tau lepton(s)'"),
    (r"\bnon-(prompt|zero|uniform|resonant|perturbative|negligible|linear|isolated|collinear)\b", "American style: no hyphen after 'non' (fine if British)"),
    (r"\b(anti-kt|anti-k_?t)\b", "use the anti-\\kt macro"),
    (r"\b\w+ly-\w+", "no hyphen after an -ly adverb"),
    (r"\bwhich\b", "check which/that: 'which' only for nonrestrictive clauses, preceded by a comma"),
]

# Rules that are too noisy to report on every hit: report the count once.
SUMMARY_ONLY = {"check which/that: 'which' only for nonrestrictive clauses, preceded by a comma",
                "possible sentence starting with a numeral or acronym"}

LOC = re.compile(r"^\[(p\d+(?: L\d+)?)\]\s?")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    hits = defaultdict(list)
    compiled = []
    for pat, msg in RULES:
        flags = 0 if pat.startswith("(?-i)") else re.IGNORECASE
        compiled.append((re.compile(pat.replace("(?-i)", ""), flags), msg))

    spellings = {"american": 0, "british": 0}
    brit = re.compile(r"\b(colour|centre|labelled|modelled|behaviour|flavour|analyse|programme|favour)\w*", re.I)
    amer = re.compile(r"\b(color|center|labeled|modeled|behavior|flavor|analyze|favor)\w*", re.I)

    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh, start=1):
            m = LOC.match(line)
            loc = m.group(1) if m else f"line{i}"
            text = line[m.end():] if m else line
            if text.lstrip().startswith("%"):
                continue  # LaTeX comment
            spellings["british"] += len(brit.findall(text))
            spellings["american"] += len(amer.findall(text))
            for rx, msg in compiled:
                for mm in rx.finditer(text):
                    snippet = text[max(0, mm.start() - 40): mm.end() + 40].strip()
                    hits[msg].append((loc, snippet))

    print(f"English spelling signals: {spellings}  (mixed counts suggest inconsistency)\n")
    for msg, items in hits.items():
        if msg in SUMMARY_ONLY:
            print(f"== {msg}: {len(items)} occurrences (review manually)\n")
            continue
        print(f"== {msg}  [{len(items)}]")
        for loc, snip in items[:40]:
            print(f"   {loc}: ...{snip}...")
        if len(items) > 40:
            print(f"   ... {len(items) - 40} more")
        print()


if __name__ == "__main__":
    main()
