#!/usr/bin/env python3
"""Regression tests for the cms-paper-review scripts, on a small made-up LaTeX paper.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage: python3 tests/regression/run_regression.py

Builds the paper in a temporary folder, runs the scripts on it and checks the result of
each case. The LaTeX cases need only Python. The PDF cases also need pdflatex (latexmk),
pdftotext and pdfplumber; they are skipped, and reported as skipped, when these are missing.
Exit code 0 when every case that ran passed, 1 otherwise.

Each case is a problem found in a code review:
- pull request 3, Copilot: colons in "Also at" locations, margin line numbers, quotes from
  comments, bibliography locations, packages loaded through a local class, appendices
  after the acknowledgements;
- review of v0.3.1, ChatGPT: literal LaTeX quotes ("datadriven" is not "data-driven"),
  check_source.py on a single .tex file.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "..", "scripts")

FILES = {
    "mycls.cls": "\\NeedsTeXFormat{LaTeX2e}\n\\ProvidesClass{mycls}\n\\LoadClass{article}\n"
                 "\\RequirePackage{onlyviaclass}\n",
    "onlyviaclass.sty": "\\ProvidesPackage{onlyviaclass}\n",
    "unused.sty": "\\ProvidesPackage{unused}\n",
    "main.tex": "\\documentclass{mycls}\n\\usepackage{lineno}\n\\linenumbers\n\\begin{document}\n"
                "\\input{sections/intro}\n\\section*{Acknowledgments}\n"
                "We thank the NSF and the DOE for support.\n\\appendix\n\\section{Extra}\n"
                "The ABC method is used here without definition.\n"
                "\\bibliographystyle{plain}\n\\bibliography{refs}\n\\end{document}\n",
    "sections/intro.tex": "\\section{Introduction}\nWe use a data-driven method to estimate the background.\n"
                          "% This sentence was removed from the paper entirely.\n"
                          "The signal region is defined by two jets.\n",
    "refs.bib": "@article{a,\n  title = {A study of something},\n  author = {Someone},\n  year = {2020}\n}\n",
}

# (name, review text, expected exit code, text that must appear in the output or None)
LATEX_QUOTES = [
    ("Also at, location with a colon",
     'A1. sections/intro.tex:2\nOriginal: "data-driven method"\n'
     'Also at sections/intro.tex:4: "two jets" -> "two jets."\n', 0, "found at their location: 2"),
    ("Also at, wrong quote is reported",
     'A1. sections/intro.tex:2\nOriginal: "data-driven method"\n'
     'Also at sections/intro.tex:4: "three jets" -> "x"\n', 1, 'not found: "three jets"'),
    ("quote from a comment is reported",
     'A1. sections/intro.tex:3\nOriginal: "removed from the paper entirely"\nReplace it.\n',
     1, "commented-out text"),
    ("the word 'comment' alone does not make a comment about the source",
     'A1. sections/intro.tex:3\nOriginal: "removed from the paper entirely"\nThis comment is about wording.\n',
     1, "commented-out text"),
    ("a comment about the source files may quote a comment",
     'B1. Source files: sections/intro.tex:3\nOriginal: "removed from the paper entirely"\n'
     'Remove the commented-out line before uploading.\n', 0, None),
    ("a quote holding the % itself is about the source",
     'A1. sections/intro.tex:3\nOriginal: "% This sentence was removed"\nDelete the line.\n', 0, None),
    ("bibliography location, right line",
     'A1. refs.bib:2\nOriginal: "A study of something"\n', 0, None),
    ("bibliography location, wrong line",
     'A1. refs.bib:30\nOriginal: "A study of something"\n', 1, "quote is at refs.bib:2"),
    ("LaTeX quote must be literal",
     'A1. sections/intro.tex:2\nOriginal: "datadriven method"\n', 1, "not found"),
    ("LaTeX quote across a line break",
     'A1. sections/intro.tex:2\nOriginal: "estimate the background. The signal region"\n', 0, None),
]

PDF_QUOTES = [
    ("PDF margin line number",
     'A1. L7\nOriginal: "The ABC method is used here"\n\nA2. L2\nOriginal: "two jets"\n', 0,
     "found at their location: 2"),
    ("PDF quote keeps the hyphen-tolerant matching",
     'A1. L2\nOriginal: "datadriven method"\n', 0, None),
]


def run(args):
    p = subprocess.run([sys.executable, "-I"] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def check(results, name, ok, out):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok:
        print("      " + out.strip().replace("\n", "\n      "))


def main():
    results, skipped = [], []
    tmp = tempfile.mkdtemp(prefix="cms-review-regression-")
    try:
        proj = os.path.join(tmp, "paper")
        for name, text in FILES.items():
            path = os.path.join(proj, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(text)
        script = lambda s: os.path.join(SCRIPTS, s)  # noqa: E731

        for k, (name, review, code, expect) in enumerate(LATEX_QUOTES):
            rpath = os.path.join(tmp, f"latex_{k}.txt")
            with open(rpath, "w") as fh:
                fh.write(review)
            rc, out = run([script("check_quotes.py"), rpath, proj])
            check(results, "check_quotes, LaTeX: " + name, rc == code and (expect is None or expect in out), out)

        rc, out = run([script("check_source.py"), proj])
        unused = out.split("never loads", 1)[-1]
        check(results, "check_source: package loaded only through a local class is kept",
              "onlyviaclass.sty" not in unused and "unused.sty" in unused, out)
        rc, out = run([script("check_source.py"), os.path.join(proj, "main.tex")])
        check(results, "check_source: accepts a single .tex file", rc == 0 and "Main file: main.tex" in out, out)

        rc, out = run([script("check_style.py"), proj])
        check(results, "check_style, LaTeX: appendix after the acknowledgements is checked",
              "ABC" in out and "NSF" not in out, out)

        tools = shutil.which("latexmk") and shutil.which("pdftotext")
        try:
            import pdfplumber  # noqa: F401
        except ImportError:
            tools = None
        if not tools:
            skipped.append("PDF cases (need latexmk, pdftotext and pdfplumber)")
        else:
            for numbered in (True, False):
                d = os.path.join(tmp, "numbered" if numbered else "plain")
                shutil.copytree(proj, d)
                if not numbered:
                    with open(os.path.join(d, "main.tex")) as fh:
                        text = fh.read().replace("\\usepackage{lineno}\n\\linenumbers\n", "")
                    with open(os.path.join(d, "main.tex"), "w") as fh:
                        fh.write(text)
                subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-quiet", "main.tex"],
                               cwd=d, capture_output=True)
                pdf = os.path.join(d, "main.pdf")
                label = "with margin line numbers" if numbered else "without line numbers"
                if not os.path.isfile(pdf):
                    skipped.append(f"PDF cases {label} (the test paper did not compile)")
                    continue
                rc, txt = run([script("extract_pdf.py"), pdf])
                tpath = os.path.join(d, "main.txt")
                with open(tpath, "w") as fh:
                    fh.write(txt)
                rc, out = run([script("check_style.py"), tpath])
                check(results, f"check_style, PDF {label}: appendix after the acknowledgements is checked",
                      "ABC" in out and "NSF" not in out, out)
                if numbered:
                    for k, (name, review, code, expect) in enumerate(PDF_QUOTES):
                        rpath = os.path.join(tmp, f"pdf_{k}.txt")
                        with open(rpath, "w") as fh:
                            fh.write(review)
                        rc, out = run([script("check_quotes.py"), rpath, pdf])
                        check(results, "check_quotes, PDF: " + name,
                              rc == code and (expect is None or expect in out), out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(os.path.join(SCRIPTS, "__pycache__"), ignore_errors=True)

    for s in skipped:
        print("SKIP  " + s)
    print(f"SUMMARY={sum(results)}/{len(results)}")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
