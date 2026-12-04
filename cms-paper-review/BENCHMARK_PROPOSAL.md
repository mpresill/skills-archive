# Benchmark proposal: the skill against real CMS reviews

**Status:** proposal for the future, not started (December 2026).
**Authors:** Matteo Presilla, with Claude (Anthropic).

## The idea
Run the skill on old CMS paper drafts as they were before review. Then measure two things:
- how much of the real ARC and CWR review it reproduces;
- whether its edits bring the draft closer to the published paper.

Each paper exists in three versions:
- **Original:** the draft before review, as submitted to the ARC (GitLab tag or CADI upload).
- **Skill-edited:** the original with the skill's suggested fixes applied.
- **Final:** the version after the ARC, the CWR and final reading, as submitted to the journal.

**References for the comparison:**
- **What reviewers asked:** the real review comments (ARC and CWR comments in CADI, with their Type A and Type B labels).
- **What the text became:** the final paper.

Changes in the final paper that came from new results, not from review, are left out.

## Procedure
1. Collect the three versions and the real comments for each paper, in a private place (never a public repository).
2. Run the skill three times on the original: full mode, CMS rules on, no network access.
3. Apply the fixes. Type A fixes are applied automatically where the quote matches exactly. Type B comments are kept as a list.
4. Match the skill's comments to the real comments with a blind grader. A human checks a random 20% of the matches.
5. Grade every skill comment that matches no real comment: correct and useful, partly right, wrong, or taste. A correct unmatched comment counts in the skill's favour.
6. For each sentence that changed between original and final, check whether the skill's version moved it closer to the final wording.
7. Score each paper, then average over papers and runs, keeping the spread.

## Scores
Each score is reported for Type A and Type B separately.

| Measure | Question | Count |
|---|---|---|
| Recall | How much of the real review did the skill find? | Real comments matched by a skill comment / all real comments |
| Precision | How much of what it says is right? | Skill comments graded correct / all skill comments |
| False rate | How often would it mislead the authors? | Skill comments graded wrong / all skill comments |
| Edit gain | Do its fixes move the text towards the final paper? | Formula below, averaged over changed sentences |
| Over-editing | Does it change text that reviewers left alone? | Changed sentences identical in original and final / all sentences it changed |

Edit gain for one sentence that changed between original and final:

$$
g = \frac{d(O, F) - d(S, F)}{d(O, F)}
$$

The symbols:
- $O$: the original sentence.
- $S$: the skill-edited sentence.
- $F$: the final sentence.
- $d$: the word-level edit distance.

$g = 1$ means the skill reached the final wording, $g = 0$ means no progress, and $g < 0$ means it moved away.

**Ranking of skill versions:** compare measure by measure. If one number is needed, use the F1 score for Type B, with the false rate as a cut: a version that misleads more than 5% of the time ranks last.

## Sample size and leakage
- **Pilot:** 5 papers, to test the matching and scoring.
- **Result:** 20 papers, mixing physics groups (SMP, HIG, EXO, SUS), letters and long papers.
- **Leakage:** the model's knowledge ends in June 2026, so use papers whose final version appeared on arXiv after July 2026. Earlier papers count only as a separate check. Runs have no network access.

## What is needed per paper
- The pre-review draft: the LaTeX source at the ARC submission tag, and its PDF.
- The ARC and CWR comments from CADI, with Type A/B labels and the authors' replies.
- The final version: the LaTeX source at the journal submission tag.

**Before starting:** these documents are internal to CMS. Check the collaboration's rules on using external AI services with internal documents.
