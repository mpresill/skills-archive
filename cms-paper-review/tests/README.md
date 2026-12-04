# Test log — cms-paper-review

Each test run gets one folder: `tests/YYYY-MM-DD_<short-name>/`, containing:
- `setup.md` — paper used, skill version (git commit), mode and flags, input type (pdf / latex / overleaf), who ran it and where (chat, Claude Code, Chrome).
- `review_<input>.txt` — the review file the skill produced for each input type.
- `evaluation.md` — what was checked and the result: comments that were correct, false positives, missed issues, wrong line locations, Type A/B misclassifications, and differences between input types.

This repository is public. Never commit drafts or reviews of papers that are not public yet (CMS internal drafts, papers before arXiv). Put those runs in `tests/_embargoed/<run>/`: git ignores that folder. Once the paper is on the arXiv, move the run folder up into `tests/` and commit it.

| Date | Paper | Inputs | Skill version | Result summary |
|---|---|---|---|---|
| 2026-12-03 | Embargoed phenomenology roadmap (details after arXiv posting) | PDF, LaTeX, Overleaf | v0.1 | 0 false in 97 graded comments; 10 fixes identified for v0.2. Run folder in `_embargoed/`. |
| 2026-12-03 | Same embargoed paper, rerun | PDF, LaTeX | v0.2 | 75 of 76 sampled comments correct (v0.1: 64 of 71); all quotes findable; new bibliography and source checks work; coverage of key issues not improved (single run per version). |
| 2026-12-03 | Same embargoed paper, repeated runs | PDF, LaTeX | v0.2 x3, v0.3 x3 | v0.3: 80 of 84 sampled comments correct, none false; key issues (mean of 3) LaTeX 25.7 of 31 (v0.2: 24.0), PDF 23.5 of 29 (v0.2: 22.7), smaller spread; numbers read off figures still missed. |
