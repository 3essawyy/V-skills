# `_review-build/` files

## outline.md

```markdown
# Outline: <COURSE> <Exam> Review   (mode: full | single ch<N>)

## Scope
- In: <Lec/slide ranges, sheets>   Out: <exclusions>   Announcement: <quote or "none">

## Mastery (source: <Sessions/NN_...md>, confirmed with user <date>)
| Topic | Level |

## Format profile (past exams)
| Paper | Types | Marks | Notes |
Latest-semester changes: <...>
Format shift: <none | announcement says X; drills converted as "mirrors ... (converted to MMCQ)">

## Topic weights
<!-- share = % of paper marks (equal share per question if no marks); papers in one semester averaged -->
| Topic | <Latest sem> (x2) | <Prev sem> (x1.5) | <Older sem> (x1) | ... | Score % | Base priority |
Thresholds: >=25 Highest, 10-25 High, 3-10 Medium, <3 Skim.

## Chapter plan
<!-- check.py reads this table: keep the column order; number every chapter (no letters); escape | as \| -->
| Ch | Title | Sources | Priority | Max lines | Max drills | Linked past Qs | Why |
|---|---|---|---|---|---|---|---|
| 1 | <title> | Lec01-02 | Skim | 150 | 2 | — | score 1.5% |
| 2 | <title> | Lec03 s18-36, Sheet1 | Highest | 650 | 6 | Sp25 Q1, F24 Q2 | score 44% |
| 3 | <title> | Lec05 | High | 450 | 4 | — | score 0%; announced (min Medium); mastery below median (+1) |
| 4 | Closed-Book Formula List | all | — | 150 | 0 | — | — |

Front 60 + sum = <n> / 4000

## Conflicts and gaps
- <lecture vs sheet vs past solution; unsolved / illegible past questions; missing papers>

## Gate answers (verbatim) and defaults used
- <user's answers; defaults for anything unanswered>

## Actuals (filled at the end)
| Ch | Lines | Drills |
```

## ledger.md

One line per question-like item (past Q, worked example, drill, mock Q). `check.py --ledger` flags repeated skills: a near-identical skill fails, and a reworded overlap warns.
Write "or" instead of a raw `|` in cells (or escape it as `\|`).

```markdown
| ID | Where | Skill tested | Mirrors | Variant of |
|---|---|---|---|---|
| Sp25-Q1 | past | 2-class 1-D Gaussian, equal priors -> threshold | — | — |
| P2.3 | ch2 | 2-class 1-D Gaussian, UNEQUAL priors + P(error) | Sp25-Q1 | Sp25-Q1 (adds priors + error area) |
```
