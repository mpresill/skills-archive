#!/usr/bin/env python3
"""Extract the text of a paper PDF with locations a reviewer can cite.

Usage: python3 extract_pdf.py draft.pdf > draft.txt

Two cases, detected automatically:
- The draft prints margin line numbers (CMS drafts, lineno package): each output
  line is "[p3 L112] text". Detection needs many small integers at the left margin
  that increase through the document; table-of-contents entries, page numbers and
  figure tick labels do not qualify.
- No margin line numbers: the text is split into paragraphs, one per output line,
  "[p3 ¶2] text", numbered within each page. Cite these as "p3, para 2".

Text comes from pdftotext (poppler), which keeps the reading order better than
other extractors. Known limits: subscripts and superscripts can land on their own
line, and text inside figures can appear between paragraphs. A word broken at a
line end keeps its hyphen ("polari- sation" becomes "polari-sation"), so do not
quote across such a break: a quote must be findable with Ctrl+F in the PDF viewer.
"""
import re
import subprocess
import sys


def pdftotext_pages(path, layout=False):
    args = ["pdftotext"] + (["-layout"] if layout else []) + [path, "-"]
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    pages = out.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def margin_numbers(path):
    """Return {page: [(number, text), ...]} if the PDF has margin line numbers, else None."""
    try:
        import pdfplumber
    except ImportError:
        return None
    result, total_lines, numbered, increasing, last = {}, 0, 0, 0, 0
    with pdfplumber.open(path) as pdf:
        for p_index, page in enumerate(pdf.pages, start=1):
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
            rows = {}
            for w in words:
                rows.setdefault(round(w["top"] / 3), []).append(w)
            lines = []
            for key in sorted(rows):
                row = sorted(rows[key], key=lambda w: w["x0"])
                total_lines += 1
                first = row[0]
                if (first["text"].isdigit() and first["x0"] < page.width * 0.12
                        and first.get("size", 10) <= 9 and len(row) > 1):
                    n = int(first["text"])
                    numbered += 1
                    if n > last:
                        increasing += 1
                        last = n
                    lines.append((n, " ".join(w["text"] for w in row[1:])))
                else:
                    lines.append((None, " ".join(w["text"] for w in row)))
            result[p_index] = lines
    # Real margin numbering: a large share of lines numbered, almost always increasing.
    if total_lines and numbered / total_lines > 0.5 and increasing / max(numbered, 1) > 0.9:
        return result
    return None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    numbered = margin_numbers(path)
    if numbered:
        print("# margin line numbers detected: locations are [page Lline]")
        for p, lines in numbered.items():
            for n, text in lines:
                print(f"[p{p} L{n}] {text}" if n else f"[p{p}] {text}")
        return
    print("# no margin line numbers: locations are [page ¶paragraph]; cite as 'p3, para 2'")
    for p, text in enumerate(pdftotext_pages(path), start=1):
        paras = [re.sub(r"\s*\n\s*", " ", block).strip() for block in re.split(r"\n\s*\n", text)]
        k = 0
        for para in paras:
            if not para:
                continue
            k += 1
            print(f"[p{p} ¶{k}] {para}")


if __name__ == "__main__":
    main()
