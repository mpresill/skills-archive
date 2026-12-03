#!/usr/bin/env python3
"""Check that every "Original:" quote in a review can be found at its location.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage:
  python3 check_quotes.py review.txt <project folder | main.tex>    LaTeX source
  python3 check_quotes.py review.txt draft.pdf                       PDF

For each comment with an "Original:" line, the quote must appear:
- LaTeX: in the cited file, within 3 lines of the cited line ("file.tex:120");
- PDF: on the cited page ("p5, para 2", "L45" with margin numbers: anywhere on
  the page that holds that line).
Comparison ignores differences in whitespace, line breaks, ligatures and typographic
quotes, and tolerates a line-break hyphen. Run it before delivering; fix or
shorten every quote it reports.
"""
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_files import find_main, included_files, read, rel  # noqa: E402

COMMENT = re.compile(r"^([AB]\d+)\.\s+(.*)$", re.M)


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    for a, b in (("−", "-"), ("–", "-"), ("—", "-"), ("’", "'"), ("‘", "'"),
                 ("“", '"'), ("”", '"'), ("‑", "-")):
        s = s.replace(a, b)
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)
    s = re.sub(r"(\w)-(\w)", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip()


def comments(review):
    text = read(review)
    marks = list(COMMENT.finditer(text))
    for k, m in enumerate(marks):
        body = text[m.end(): marks[k + 1].start() if k + 1 < len(marks) else len(text)]
        quotes = re.findall(r'^Original:\s*"(.*)"\s*$', body, re.M)
        if quotes:
            yield m.group(1), m.group(2).strip(), quotes
        for where, q in re.findall(r'^Also at\s+([^:]+?):\s*"(.*?)"\s*->', body, re.M):
            yield m.group(1) + " (also at)", where.strip(), [q]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    review, target = sys.argv[1], sys.argv[2]
    found = missing = 0
    problems = []
    if target.lower().endswith(".pdf"):
        pages = subprocess.run(["pdftotext", target, "-"], capture_output=True, text=True, check=True).stdout.split("\f")
        npages = [norm(p) for p in pages]
        whole = " ".join(npages)
        for cid, where, quotes in comments(review):
            m = re.search(r"\bp\.?\s*(\d+)", where)
            for q in quotes:
                nq = norm(q)
                ok_page = m and int(m.group(1)) <= len(npages) and nq in npages[int(m.group(1)) - 1]
                if ok_page or (not m and nq in whole):
                    found += 1
                elif nq in whole:
                    missing += 1
                    page = next(i for i, p in enumerate(npages, 1) if nq in p) if any(nq in p for p in npages) else "?"
                    problems.append(f"{cid} ({where}): quote is on page {page}, not at the cited location")
                else:
                    missing += 1
                    problems.append(f'{cid} ({where}): not found in the PDF: "{q[:80]}"')
    else:
        main_tex = find_main(target)
        files = {rel(f, main_tex): read(f).split("\n") for f in included_files(main_tex)}
        base = os.path.dirname(os.path.abspath(main_tex))
        for root, _, names in os.walk(base):
            for n in names:
                if n.endswith(".bib"):
                    p = os.path.join(root, n)
                    files[rel(p, main_tex)] = read(p).split("\n")
        for cid, where, quotes in comments(review):
            m = re.search(r"([\w./-]+\.tex):(\d+)", where)
            for q in quotes:
                nq = norm(q)
                if m and m.group(1) in files:
                    lines = files[m.group(1)]
                    n = int(m.group(2))
                    window = norm(" ".join(lines[max(0, n - 4): n + 3]))
                    if nq in window:
                        found += 1
                        continue
                    elsewhere = [f"{f}:{i}" for f, ls in files.items() for i, l in enumerate(ls, 1) if nq and nq in norm(l)]
                    missing += 1
                    problems.append(f"{cid} ({where}): " + (f"quote is at {', '.join(elsewhere[:3])}" if elsewhere
                                                             else f'not found: "{q[:80]}"'))
                else:
                    hit = any(nq in norm(" ".join(ls)) for ls in files.values())
                    found += hit
                    missing += not hit
                    if not hit:
                        problems.append(f'{cid} ({where}): no file:line location and quote not found: "{q[:80]}"')
    print(f"Quotes checked: {found + missing}; found at their location: {found}; problems: {missing}")
    for p in problems:
        print("   " + p)
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
