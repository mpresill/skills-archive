#!/usr/bin/env python3
"""Extract the text of a paper PDF with locations a reviewer can cite.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage: python3 extract_pdf.py draft.pdf > draft.txt

Two cases, detected automatically:
- The draft prints margin line numbers (CMS drafts, lineno package): each output
  line is "[p3 L112] text". Detection needs many small integers at the left margin
  that increase through the document.
- No margin line numbers: body text is split into paragraphs, "[p3 ¶2] text",
  numbered within each page. Cite these as "p3, para 2". Section headings are
  "[p3 heading] ...", figure and table captions "[p3 caption] Figure 1: ...", and
  text drawn inside figures (axis labels, legends) is collected into one
  "[p3 figure text] ..." line per page, which does not count as a paragraph.

Paragraphs are found from the layout: a new paragraph starts at an indented line,
after a vertical gap, at a heading, or at a caption. Text smaller than the body
font is treated as figure text. Requires pdfplumber; falls back to pdftotext
(paragraphs then follow blank lines only).

Quoting: a word broken at a line end is joined ("differ-ential" becomes
"differential") when the joined word appears elsewhere in the paper; otherwise the
hyphen is kept ("semi-leptonic"). Do not quote across subscripts or symbols: a
quote must be findable with Ctrl+F in the PDF viewer. scripts/check_quotes.py
checks each quote.
"""
import re
import statistics
import subprocess
import sys
from collections import Counter

CAPTION = re.compile(r"^(Figure|Fig\.|Table)\s*\d+[:.]")


def margin_numbers(pdf):
    result, total_lines, numbered, increasing, last = {}, 0, 0, 0, 0
    for p_index, page in enumerate(pdf.pages, start=1):
        # group words into lines by baseline: margin numbers are often in a smaller font,
        # so their tops differ from the text line's but their bottoms almost match
        rows, last_bottom = {}, None
        for w in sorted(page.extract_words(), key=lambda w: w["bottom"]):
            if last_bottom is None or w["bottom"] - last_bottom > 2.5:
                key = len(rows)
                rows[key] = []
            rows[key].append(w)
            last_bottom = w["bottom"]
        # left edge of the text column: margin numbers sit to the left of it (not at a fixed
        # fraction of the page width, which depends on the paper's margins)
        starts = sorted(next(w["x0"] for w in sorted(r, key=lambda w: w["x0"]) if not w["text"].isdigit())
                        for r in rows.values() if any(not w["text"].isdigit() for w in r))
        text_left = starts[len(starts) // 10] if starts else page.width * 0.12
        lines = []
        for key in sorted(rows):
            row = sorted(rows[key], key=lambda w: w["x0"])
            total_lines += 1
            first = row[0]
            if first["text"].isdigit() and first["x1"] < text_left - 2 and len(row) > 1:
                n = int(first["text"])
                numbered += 1
                if n > last:
                    increasing += 1
                    last = n
                lines.append((n, " ".join(w["text"] for w in row[1:])))
            else:
                lines.append((None, " ".join(w["text"] for w in row)))
        result[p_index] = lines
    if total_lines and numbered / total_lines > 0.5 and increasing / max(numbered, 1) > 0.9:
        return result
    return None


def page_lines(page):
    out = []
    for l in page.extract_text_lines(layout=False, strip=True, return_chars=True, x_tolerance=1.2):
        sizes = [c["size"] for c in l["chars"] if c["text"].strip()]
        if not sizes:
            continue
        out.append(dict(text=l["text"], x0=l["x0"], x1=l["x1"], top=l["top"], bottom=l["bottom"],
                        size=statistics.median(sizes)))
    return out


def paragraphs(pdf):
    all_lines = {i: page_lines(p) for i, p in enumerate(pdf.pages, start=1)}
    sizes = Counter(round(l["size"], 1) for ls in all_lines.values() for l in ls for _ in range(len(l["text"])))
    body = sizes.most_common(1)[0][0]
    body_lines = [l for ls in all_lines.values() for l in ls if abs(l["size"] - body) < 0.3]
    left = Counter(round(l["x0"]) for l in body_lines).most_common(1)[0][0]
    right = statistics.median(l["x1"] for l in body_lines)
    gaps = [b["top"] - a["top"] for ls in all_lines.values() for a, b in zip(ls, ls[1:])
            if abs(a["size"] - body) < 0.3 and abs(b["size"] - body) < 0.3 and 0 < b["top"] - a["top"] < 3 * body]
    step = statistics.median(gaps) if gaps else 1.25 * body

    vocabulary = set(w.lower() for ls in all_lines.values() for l in ls
                     for w in re.findall(r"(?<![-\w])[A-Za-z]+(?![-\w])", l["text"]))
    for p, lines in all_lines.items():
        figure_text, blocks, cur, kind, prev = [], [], [], None, None
        lines = sorted(lines, key=lambda l: (round(l["top"]), l["x0"]))
        for l in lines:
            text = l["text"]
            if re.fullmatch(r"\d{1,3}", text) and l["top"] > 0.85 * pdf.pages[p - 1].height:
                continue  # page number
            small = l["size"] < 0.8 * body or (len(text) < 40 and not re.search(r"[A-Za-z]{3,}", text))
            heading = l["size"] > body + 0.8 and len(text) < 120
            if small and not (kind == "caption" and prev is not None and l["top"] - prev["top"] < 2 * step):
                figure_text.append(text)
                continue
            new = (prev is None or heading or kind == "heading" or CAPTION.match(text)
                   or l["x0"] > prev["x0"] + 6 and kind != "caption"
                   or l["top"] - prev["top"] > 1.6 * step or l["top"] < prev["top"] - step)
            if new and cur:
                blocks.append((kind, cur))
                cur = []
            if new:
                kind = "heading" if heading else "caption" if CAPTION.match(text) else "para"
            if cur and re.search(r"[a-z]-$", cur[-1]) and re.match(r"[a-z]", text):
                head = re.search(r"([A-Za-z]+)-$", cur[-1]).group(1)
                tail = re.match(r"[a-z]+", text).group(0)
                # a line-break hyphen: drop it if the joined word occurs elsewhere in the paper
                joiner = "" if (head + tail).lower() in vocabulary else "-"
                cur[-1] = cur[-1][:-1] + joiner + text
            else:
                cur.append(text)
            prev = l
        if cur:
            blocks.append((kind, cur))
        k = 0
        for kind, parts in blocks:
            text = " ".join(parts)
            if kind == "para":
                k += 1
                yield f"[p{p} ¶{k}] {text}"
            else:
                yield f"[p{p} {kind}] {text}"
        if figure_text:
            yield f"[p{p} figure text] {' | '.join(figure_text)}"


def fallback(path):
    out = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=True).stdout
    for p, text in enumerate(out.split("\f"), start=1):
        k = 0
        for block in re.split(r"\n\s*\n", text):
            block = re.sub(r"\s*\n\s*", " ", block).strip()
            if block:
                k += 1
                yield f"[p{p} ¶{k}] {block}"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    try:
        import pdfplumber
        pdf = pdfplumber.open(path)
    except ImportError:
        print("# pdfplumber not installed: paragraphs follow pdftotext blank lines (less reliable)")
        for line in fallback(path):
            print(line)
        return
    numbered = margin_numbers(pdf)
    if numbered:
        print("# margin line numbers detected: locations are [page Lline]")
        for p, lines in numbered.items():
            for n, text in lines:
                print(f"[p{p} L{n}] {text}" if n else f"[p{p}] {text}")
        return
    print("# no margin line numbers: locations are [page ¶paragraph]; cite as 'p3, para 2'."
          " Headings, captions and figure text are labelled and not counted as paragraphs.")
    for line in paragraphs(pdf):
        print(line)


if __name__ == "__main__":
    main()
