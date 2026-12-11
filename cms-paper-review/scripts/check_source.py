#!/usr/bin/env python3
"""Check what a LaTeX project would publish with its source on arXiv.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage: python3 check_source.py <project folder | main.tex>

Given a .tex file, that file is the main file and its folder is the project.

arXiv distributes the LaTeX source, comments included. This lists:
- internal notes inside comments: TODO/FIXME, reviewer initials ("% GS:"),
  "missing", red text, AI-assistant mentions, speaker/contact lines;
- commented-out blocks (comment environments, \\iffalse, long runs of % lines);
- files in the folder that the compiled paper does not use (.tex not included,
  images not in \\includegraphics, notes, old PDFs).
Everything found is a candidate for removal before upload. Suggest
arxiv_latex_cleaner (https://github.com/google-research/arxiv-latex-cleaner),
which strips comments and unused files. Report this in the review as one Type B
comment ("Source files"), with the locations.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_files import find_main, included_files, read, rel, strip_comments  # noqa: E402

NOTE = re.compile(
    r"TODO|FIXME|XXX|\bTBD\b|\bmissing\b|\bto be (?:added|checked|fixed)\b|\\color\{red\}|\\textcolor\{red\}|\\todo"
    r"|claude|chatgpt|gpt-?\d|\bLLM\b|copilot|gemini|\bspeaker\b|^\s*%+\s*[A-Z]{2,3}\s*:",
    re.I)
GRAPHICS = re.compile(r"\\includegraphics\*?(?:\[[^\]]*\])?\{([^}]+)\}")
IMAGE_EXT = (".pdf", ".png", ".jpg", ".jpeg", ".eps")
KEEP = (".bib", ".bst", ".sty", ".cls", ".bbl", ".latexmkrc", ".gitignore")


def main():
    if len(sys.argv) != 2 or not (os.path.isdir(sys.argv[1]) or sys.argv[1].endswith(".tex") and os.path.isfile(sys.argv[1])):
        sys.exit(__doc__)
    if os.path.isdir(sys.argv[1]):
        folder = sys.argv[1]
        main_tex = find_main(folder)
    else:  # the chosen main file; the folder around it is the project (useful when it holds several drafts)
        main_tex = sys.argv[1]
        folder = os.path.dirname(os.path.abspath(main_tex))
    used = included_files(main_tex)
    print(f"Main file: {rel(main_tex, main_tex)}; compiled .tex files: {', '.join(rel(f, main_tex) for f in used)}\n")

    graphics = set()
    for f in used:
        for g in GRAPHICS.findall(strip_comments(read(f))):
            graphics.add(os.path.normpath(g))

    print("== Internal notes inside comments (published with the source)")
    n_notes = 0
    for f in used:
        raw = read(f).split("\n")
        in_comment_env = False
        for i, line in enumerate(raw, start=1):
            if "\\begin{comment}" in line:
                in_comment_env = True
            commented = in_comment_env or re.match(r"^\s*%", line) or re.search(r"(?<!\\)%", line)
            if commented and NOTE.search(line) and not re.match(r"^\s*%\s*\\(?:re)?newcommand", line):
                n_notes += 1
                if n_notes <= 40:
                    print(f"   {rel(f, main_tex)}:{i}: {line.strip()[:110]}")
            if "\\end{comment}" in line:
                in_comment_env = False
    print(f"   [{n_notes} lines]\n")

    print("== Commented-out text per compiled file")
    for f in used:
        text = read(f)
        lines = text.split("\n")
        pct = sum(1 for l in lines if re.match(r"^\s*%", l))
        blocks = [(text.count("\n", 0, m.start()) + 1, text.count("\n", 0, m.end()) + 1)
                  for m in re.finditer(r"\\begin\{comment\}.*?\\end\{comment\}|\\iffalse\b.*?\\fi\b", text, re.S)]
        if pct or blocks:
            desc = ", ".join(f"lines {a}-{b}" for a, b in blocks)
            print(f"   {rel(f, main_tex)}: {pct} comment lines of {len(lines)}" + (f"; comment blocks at {desc}" if blocks else ""))
    print()

    print("== Files not used by the compiled paper")
    used_abs = set(map(os.path.abspath, used))
    base = os.path.dirname(os.path.abspath(main_tex))
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files:
            p = os.path.abspath(os.path.join(root, name))
            r = os.path.relpath(p, base)
            if p in used_abs or name.endswith(KEEP) or name.startswith("."):
                continue
            if name.lower().endswith(IMAGE_EXT):
                stem = os.path.splitext(r)[0]
                if any(os.path.normpath(g) in (r, stem) or os.path.splitext(os.path.normpath(g))[0] == stem
                       or os.path.basename(g) in (name, os.path.splitext(name)[0]) for g in graphics):
                    continue
            print(f"   {r}")
    print("\n== Packages or classes in the folder that the compiled paper never loads")
    local = {}
    for root, dirs, files in os.walk(folder):
        for name in files:
            if name.endswith((".sty", ".cls")):
                local.setdefault(os.path.splitext(name)[0], []).append(os.path.join(root, name))
    load = re.compile(r"\\(?:usepackage|RequirePackage|documentclass|LoadClass|LoadClassWithOptions"
                      r"|RequirePackageWithOptions)(?:\[[^\]]*\])?\{([^}]*)\}")
    loaded, todo = set(), [strip_comments(read(f)) for f in used]
    while todo:  # follow the chain: a class or package may load further local packages
        for names in load.findall(todo.pop()):
            for stem in (s.strip() for s in names.split(",")):
                if stem and stem not in loaded:
                    loaded.add(stem)
                    todo += [strip_comments(read(p)) for p in local.get(stem, [])]
    for stem, paths in sorted(local.items()):
        if stem not in loaded:
            for p in paths:
                print(f"   {os.path.relpath(p, folder)}")
    print("\nSuggestion: run arxiv_latex_cleaner on a copy of the project before uploading.")


if __name__ == "__main__":
    main()
