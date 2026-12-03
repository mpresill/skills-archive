#!/usr/bin/env python3
"""Shared helpers: find the files a LaTeX project actually compiles, and strip comments.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Used by check_style.py, check_bib.py and check_source.py. Not meant to be run alone.
"""
import os
import re

INPUT = re.compile(r"\\(?:input|include|subfile)\s*\{([^}]+)\}")


def strip_comments(text):
    """Blank out LaTeX comments, keeping line numbers: '%' to end of line (not '\\%'),
    and whole comment / iffalse blocks."""
    def blank(m):
        return "\n" * m.group(0).count("\n")
    text = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", blank, text, flags=re.S)
    text = re.sub(r"\\iffalse\b.*?\\fi\b", blank, text, flags=re.S)
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.split("\n"))


def find_main(path):
    """Accept a .tex file or a project folder; return the main .tex file."""
    if os.path.isfile(path):
        return path
    candidates = []
    for root, _, files in os.walk(path):
        for f in files:
            if f.endswith(".tex"):
                full = os.path.join(root, f)
                with open(full, encoding="utf-8", errors="replace") as fh:
                    if "\\documentclass" in strip_comments(fh.read()):
                        candidates.append(full)
    if not candidates:
        raise SystemExit(f"no .tex file with \\documentclass under {path}")
    candidates.sort(key=lambda p: (os.path.basename(p) != "main.tex", len(p)))
    return candidates[0]


def included_files(main):
    """Files compiled from main, in order, following \\input/\\include outside comments."""
    base = os.path.dirname(os.path.abspath(main))
    seen, order = set(), []

    def visit(path):
        if path in seen or not os.path.isfile(path):
            return
        seen.add(path)
        order.append(path)
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = strip_comments(fh.read())
        for name in INPUT.findall(text):
            name = name.strip()
            cand = os.path.join(base, name if name.endswith(".tex") else name + ".tex")
            visit(cand)

    visit(os.path.abspath(main))
    return order


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def rel(path, main):
    return os.path.relpath(path, os.path.dirname(os.path.abspath(main)))
