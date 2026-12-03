#!/usr/bin/env python3
"""Extract text from a CMS draft PDF, keeping page numbers and margin line numbers.

Usage: python3 extract_pdf.py draft.pdf > draft.txt

Output lines look like:
    [p3 L112] The data were collected in 2022 with the CMS detector...
If the draft has no margin line numbers, lines look like "[p3] ...".
CMS drafts (lineno package) print line numbers as separate small words at
the left margin; this script detects a leading integer that increases
monotonically and treats it as the line number.
"""
import re
import sys


def extract_with_pdfplumber(path):
    import pdfplumber

    pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
            pages.append(text.splitlines())
    return pages


def extract_with_pdftotext(path):
    import subprocess

    out = subprocess.run(
        ["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True
    ).stdout
    return [p.splitlines() for p in out.split("\f")]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    try:
        pages = extract_with_pdfplumber(path)
    except Exception:
        pages = extract_with_pdftotext(path)

    lead = re.compile(r"^\s*(\d{1,5})\s+(.*\S.*)$")
    last_line_no = 0
    for p_index, lines in enumerate(pages, start=1):
        for raw in lines:
            if not raw.strip():
                continue
            m = lead.match(raw)
            if m:
                n = int(m.group(1))
                # Accept as a margin line number if it continues the sequence.
                if last_line_no < n <= last_line_no + 60:
                    last_line_no = n
                    print(f"[p{p_index} L{n}] {m.group(2).strip()}")
                    continue
            print(f"[p{p_index}] {raw.strip()}")


if __name__ == "__main__":
    main()
