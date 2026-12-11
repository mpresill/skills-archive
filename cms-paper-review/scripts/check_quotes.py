#!/usr/bin/env python3
"""Check that every "Original:" quote in a review can be found at its location.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage:
  python3 check_quotes.py review.txt <project folder | main.tex>    LaTeX source
  python3 check_quotes.py review.txt draft.pdf                       PDF

For each comment with an "Original:" line, the quote must appear:
- LaTeX: in the cited file, within 3 lines of the cited line ("file.tex:120");
- PDF: on the cited page ("p5, para 2"), or for "L45" on the page that holds
  margin line 45 (or the next page, for a quote that runs over the page break).
A LaTeX quote must be in compiled text, not in a comment, unless the review comment
is about the source files or commented-out text, or the quote itself holds the "%". A quote that has no checkable location is reported as
"location not checked", not as found at its location.
A LaTeX quote must match the source literally; only whitespace and line breaks may
differ ("datadriven" does not match "data-driven"). A PDF quote may also differ in
ligatures, typographic quotes and dashes, and line-break hyphens, which text
extraction changes. Run it before delivering; fix or shorten every quote it reports.
"""
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_files import find_main, included_files, read, rel, strip_comments  # noqa: E402

COMMENT = re.compile(r"^([AB]\d+)\.\s+(.*)$", re.M)


def norm_tex(s):
    """LaTeX source: the quote must be literal; only whitespace and line breaks may differ."""
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    """PDF text: also forgive what text extraction changes (ligatures, typographic quotes and
    dashes, line-break hyphens)."""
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
        # a comment about the source files may quote commented-out text; the bare word "comment"
        # is not enough ("This comment is about wording" must not qualify)
        about_source = bool(re.search(r"\bsource files?\b|\bcomment(?:ed|s)?[- ]out\b|\bcomment (?:blocks?|environments?|lines?)\b",
                                      m.group(2) + "\n" + body, re.I))
        if quotes:
            yield m.group(1), m.group(2).strip(), quotes, about_source
        # the location may itself hold colons ("sections/intro.tex:45"): the delimiter is the colon before the quote
        for where, q in re.findall(r'^Also at\s+(.+?):\s*"(.*?)"\s*->', body, re.M):
            yield m.group(1) + " (also at)", where.strip(), [q], about_source


def margin_pages(pdf_path):
    """Map each margin line number to its page, or None if the PDF has no margin numbers."""
    try:
        import pdfplumber
        from extract_pdf import margin_numbers
    except ImportError:
        return None
    with pdfplumber.open(pdf_path) as pdf:
        numbers = margin_numbers(pdf)
    if not numbers:
        return None
    return {n: page for page, lines in numbers.items() for n, _ in lines if n is not None}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    review, target = sys.argv[1], sys.argv[2]
    found = missing = unchecked = 0
    problems = []
    if target.lower().endswith(".pdf"):
        pages = subprocess.run(["pdftotext", target, "-"], capture_output=True, text=True, check=True).stdout.split("\f")
        npages = [norm(p) for p in pages]
        whole = " ".join(npages)
        line_page = None
        for cid, where, quotes, _ in comments(review):
            page = None
            m = re.search(r"\bp\.?\s*(\d+)", where)
            ml = re.match(r"L(\d+)", where)
            if m:
                page = int(m.group(1))
            elif ml:
                if line_page is None:
                    line_page = margin_pages(target) or {}
                page = line_page.get(int(ml.group(1)))
            for q in quotes:
                nq = norm(q)
                pages_here = [p for p in (page, page + 1 if ml else None) if p and p <= len(npages)] if page else []
                where_found = [i for i, p in enumerate(npages, 1) if nq in p]
                if pages_here and any(nq in npages[p - 1] for p in pages_here):
                    found += 1
                elif not page and nq in whole:
                    unchecked += 1
                    reason = "line number not found in the margin" if ml else "no page or line in the location"
                    problems.append(f"{cid} ({where}): location not checked ({reason}); quote is on page "
                                    f"{where_found[0] if where_found else '?'}")
                elif nq in whole:
                    missing += 1
                    problems.append(f"{cid} ({where}): quote is on page {where_found[0] if where_found else '?'}, "
                                    "not at the cited location")
                else:
                    missing += 1
                    problems.append(f'{cid} ({where}): not found in the PDF: "{q[:80]}"')
    else:
        main_tex = find_main(target)
        raw = {rel(f, main_tex): read(f).split("\n") for f in included_files(main_tex)}
        live = {f: strip_comments("\n".join(ls)).split("\n") for f, ls in raw.items()}
        base = os.path.dirname(os.path.abspath(main_tex))
        for root, _, names in os.walk(base):
            for n in names:
                if n.endswith(".bib"):
                    p = os.path.join(root, n)
                    raw[rel(p, main_tex)] = live[rel(p, main_tex)] = read(p).split("\n")

        def at(files, name, n, nq):
            lines = files[name]
            return nq in norm_tex(" ".join(lines[max(0, n - 4): n + 3]))

        def lines_with(files, nq):
            return [f"{f}:{i}" for f, ls in files.items() for i, l in enumerate(ls, 1) if nq and nq in norm_tex(l)]

        for cid, where, quotes, about_source in comments(review):
            m = re.search(r"([\w./-]+\.(?:tex|bib)):(\d+)", where)
            for q in quotes:
                nq = norm_tex(q)
                if m and m.group(1) in raw:
                    name, n = m.group(1), int(m.group(2))
                    if at(live, name, n, nq):
                        found += 1
                        continue
                    if at(raw, name, n, nq):
                        # a quote holding an unescaped % is quoting the source itself (a % that hides a brace)
                        if about_source or re.search(r"(?<!\\)%", q):
                            found += 1
                        else:
                            missing += 1
                            problems.append(f"{cid} ({where}): quote is in commented-out text, which is not in the paper")
                        continue
                    elsewhere = lines_with(live, nq) or lines_with(raw, nq)
                    missing += 1
                    problems.append(f"{cid} ({where}): " + (f"quote is at {', '.join(elsewhere[:3])}" if elsewhere
                                                             else f'not found: "{q[:80]}"'))
                else:
                    hit = lines_with(live, nq) or any(nq in norm_tex(" ".join(ls)) for ls in live.values())
                    if hit:
                        unchecked += 1
                        problems.append(f"{cid} ({where}): location not checked (no file:line); quote is in the paper")
                    else:
                        missing += 1
                        problems.append(f'{cid} ({where}): no file:line location and quote not found: "{q[:80]}"')
    print(f"Quotes checked: {found + missing + unchecked}; found at their location: {found}; "
          f"location not checked: {unchecked}; problems: {missing}")
    for p in problems:
        print("   " + p)
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
