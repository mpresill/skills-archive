#!/usr/bin/env python3
"""Check the bibliography of a LaTeX project.

Authors: Matteo Presilla, with Claude (Anthropic) as co-author. Part of the cms-paper-review skill
(https://github.com/mpresill/skills-archive).

Usage: python3 check_bib.py <project folder | main.tex>

Reports: cited keys missing from the .bib files; duplicate keys; different keys
pointing to the same arXiv number or DOI (the same paper cited twice); placeholder
entries ("to appear", "in preparation", "XXXX", "26XX.YYYY"); entries without
authors or collaboration; articles without DOI or arXiv number; unbalanced braces
in titles. Entries in the .bib that are never cited are listed but are harmless.

Classification for the review: a missing, wrong, duplicate or placeholder
reference is Type B; formatting of an entry is Type A.
"""
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_files import find_main, included_files, read, rel, strip_comments  # noqa: E402

CITE = re.compile(r"\\(?:no)?cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}")
ENTRY = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.I)
PLACEHOLDER = re.compile(r"to appear|in prep|in preparation|forthcoming|\bsoon\b|XXXX|YYYY|\d\dXX\.|\bTBD\b|\bWIP\b", re.I)


def fields_of(body):
    fields, i = {}, 0
    for m in re.finditer(r"(\w+)\s*=\s*", body):
        name, start = m.group(1).lower(), m.end()
        if start >= len(body):
            continue
        if body[start] == "{":
            depth, j = 0, start
            while j < len(body):
                depth += body[j] == "{"
                depth -= body[j] == "}"
                if depth == 0:
                    break
                j += 1
            fields[name] = body[start + 1:j]
        elif body[start] == '"':
            j = body.find('"', start + 1)
            fields[name] = body[start + 1:j]
        else:
            fields[name] = re.match(r"[^,\n]*", body[start:]).group(0).strip()
    return fields


def parse_bib(path):
    text = read(path)
    entries, starts = [], [m for m in ENTRY.finditer(text)]
    for k, m in enumerate(starts):
        end = starts[k + 1].start() if k + 1 < len(starts) else len(text)
        line = text.count("\n", 0, m.start()) + 1
        entries.append((m.group(1).lower(), m.group(2), line, fields_of(text[m.end():end])))
    return entries


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main_tex = find_main(sys.argv[1])
    files = included_files(main_tex)
    cited, cite_loc = [], {}
    bibnames = []
    for f in files:
        text = strip_comments(read(f))
        for i, line in enumerate(text.split("\n"), start=1):
            for m in CITE.finditer(line):
                for key in m.group(1).split(","):
                    key = key.strip()
                    if key:
                        cited.append(key)
                        cite_loc.setdefault(key, f"{rel(f, main_tex)}:{i}")
        bibnames += re.findall(r"\\(?:bibliography|addbibresource)\{([^}]+)\}", text)
    base = os.path.dirname(os.path.abspath(main_tex))
    bibs = []
    for names in bibnames:
        for n in names.split(","):
            n = n.strip()
            p = os.path.join(base, n if n.endswith(".bib") else n + ".bib")
            if os.path.isfile(p):
                bibs.append(p)
    if not bibs:
        sys.exit("no .bib file found from \\bibliography / \\addbibresource")

    entries = [(t, k, rel(b, main_tex), line, fl) for b in bibs for (t, k, line, fl) in parse_bib(b)]
    by_key = defaultdict(list)
    for e in entries:
        by_key[e[1]].append(e)
    cited_set = set(cited)
    problems = defaultdict(list)

    for key in sorted(cited_set):
        if key not in by_key:
            problems["cited but not in the .bib (prints as [?])"].append(f"{key} (cited at {cite_loc[key]})")
    for key, es in by_key.items():
        if len(es) > 1:
            problems["duplicate key"].append(f"{key} at " + ", ".join(f"{e[2]}:{e[3]}" for e in es))
    ids = defaultdict(set)
    for t, k, b, line, fl in entries:
        if k not in cited_set:
            continue
        for field in ("eprint", "doi"):
            v = fl.get(field, "").strip().lower()
            if v and not PLACEHOLDER.search(v):
                ids[(field, v)].add(k)
        blob = " ".join(fl.values())
        if PLACEHOLDER.search(blob):
            problems["placeholder or unpublished entry"].append(f"{k} ({b}:{line}): " + PLACEHOLDER.search(blob).group(0))
        if not fl.get("author") and not fl.get("collaboration"):
            problems["no author and no collaboration"].append(f"{k} ({b}:{line})")
        if t == "article" and not fl.get("doi") and not fl.get("eprint"):
            problems["article without DOI or arXiv number"].append(f"{k} ({b}:{line})")
        title = fl.get("title", "")
        if title.count("{") != title.count("}"):
            problems["unbalanced braces in title"].append(f"{k} ({b}:{line})")
    for (field, v), keys in ids.items():
        if len(keys) > 1:
            problems["same paper under different keys (cited twice)"].append(f"{field} {v}: " + ", ".join(sorted(keys)))
    uncited = sorted(k for k in by_key if k not in cited_set)

    print(f"Bibliography: {', '.join(rel(b, main_tex) for b in bibs)}; {len(cited_set)} keys cited, {len(by_key)} entries")
    for name, items in problems.items():
        print(f"== {name} [{len(items)}]")
        for it in items[:40]:
            print(f"   {it}")
        print()
    if not problems:
        print("No problems found.")
    print(f"(info) entries never cited: {len(uncited)}")


if __name__ == "__main__":
    main()
