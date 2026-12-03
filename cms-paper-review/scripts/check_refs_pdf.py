#!/usr/bin/env python3
"""Check the reference list of a PDF when no LaTeX source is available.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage: python3 check_refs_pdf.py draft.pdf

Finds the "References" section, splits it into numbered entries ([1], [2], ...)
and reports: the same arXiv number or DOI in two entries (one paper cited twice),
placeholders ("to appear", "in preparation", "XXXX", "26XX.YYYY"), entries with
and numbering gaps. Also lists entries
never cited in the text, when the text cites by number ("[12]", "[3-5]").

A missing, duplicate or placeholder reference is Type B; formatting is Type A.
"""
import re
import subprocess
import sys

PLACEHOLDER = re.compile(r"to appear|in prep|in preparation|forthcoming|\bsoon\b|XXXX|YYYY|\d\dXX\.|\bTBD\b", re.I)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = subprocess.run(["pdftotext", sys.argv[1], "-"], capture_output=True, text=True, check=True).stdout
    flat = re.sub(r"\s+", " ", text.replace("\f", " "))
    start = max(flat.rfind(" References [1]"), flat.rfind("References [1]"))
    if start < 0:
        m = list(re.finditer(r"\bReferences\b", flat))
        start = m[-1].start() if m else -1
    if start < 0:
        sys.exit("no References section found")
    body, refs = flat[:start], flat[start:]
    parts = re.split(r"\[(\d{1,3})\]\s", refs)
    entries = {}
    for k in range(1, len(parts) - 1, 2):
        entries.setdefault(int(parts[k]), parts[k + 1].strip())
    nums = sorted(entries)
    print(f"Reference list: {len(nums)} entries ([{nums[0]}]-[{nums[-1]}])" if nums else "no numbered entries")
    gaps = [n for n in range(1, nums[-1] + 1) if n not in entries] if nums else []
    if gaps:
        print(f"== numbering gaps: {gaps[:20]}")
    ids, titles = {}, {}
    for n, e in entries.items():
        e_clean = re.sub(r"(\d)\s+(\d)", r"\1\2", e)
        for key in set(re.findall(r"(?<![\d.])(\d{4}\.\d{4,5})(?![\d])", e_clean)) | \
                set(k.rstrip(".,;") for k in re.findall(r"(10\.\d{4,}/[^\s,]+)", e_clean)):
            ids.setdefault(key.lower(), set()).add(n)
        title = re.sub(r"[^a-z ]", "", e.lower())
        title = " ".join(title.split()[4:14])  # words after the author list, roughly the title
        titles.setdefault(title, set()).add(n)
    dups = {k: v for k, v in ids.items() if len(v) > 1}
    if dups:
        print("== same arXiv number or DOI in several entries (one paper cited twice):")
        for k, v in dups.items():
            print(f"   {k}: entries {sorted(v)}")
    ph = [(n, PLACEHOLDER.search(e).group(0)) for n, e in entries.items() if PLACEHOLDER.search(e)]
    if ph:
        print("== placeholder or unpublished entries:")
        for n, w in ph:
            print(f"   [{n}]: {w}: {entries[n][:100]}")
    same_title = [sorted(v) for k, v in titles.items() if len(v) > 1 and len(k) > 30 and not any(v <= d for d in dups.values())]
    if same_title:
        print(f"== entries that look like the same paper (similar author list and title): {same_title}")
    weak = []
    cited = set()
    for m in re.finditer(r"\[(\d{1,3}(?:\s*[,–-]\s*\d{1,3})*)\]", body):
        for part in re.split(r"\s*,\s*", m.group(1)):
            a = re.split(r"\s*[–-]\s*", part)
            if len(a) == 2 and a[0].isdigit() and a[1].isdigit():
                cited.update(range(int(a[0]), int(a[1]) + 1))
            elif a[0].isdigit():
                cited.add(int(a[0]))
    never = [n for n in nums if n not in cited]
    if cited and never:
        print(f"== entries never cited in the text: {never[:30]}")
    if not (gaps or dups or ph or weak or (cited and never)):
        print("No problems found.")


if __name__ == "__main__":
    main()
