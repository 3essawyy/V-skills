---
name: exam-review-notes-v2
description: Generates exam-focused review notes for a course (midterm, final, quiz) in the proven CMPS450 format, driven by past exams, under a hard length budget, with a companion file of fully solved past exams plus a recent-semester-weighted mock. Supports a full multi-chapter review or a single standalone chapter. Use when asked for "midterm review", "final review", "quiz review", "review notes", "exam prep notes", "revision sheet for chapter N", or to redo/improve an existing review. v2 can add optional draw.io figures with LaTeX labels when asked.
---

# Exam Review Notes

Builds `<Exam> Review.notes.md` (or one chapter of it) plus `<Exam> Past Exams.notes.md`.
The gold reference is `CMPS450 - Pattern Recognition and Artificial Neural Networks/Midterm/Midterm Review.notes.md`. Copy its shape, not its length.
The opposite example is CMPS403 `Midterms/v1` (13,994 lines): redundant recaps, repeated questions, drills that drifted away from the past-exam format. Every rule below exists to stop that from happening again.

## Non-negotiables

1. **Past exams are the main reference.** Format, question style, depth and topic weight follow the past papers. Content (definitions, formulas, notation, algorithms) follows the lecture. If they conflict, use the lecture, add `> ⚠ **Check:** ...`, and add a line to *Check these against the slides*. An explicit instructor announcement overrides both (see *Format shift*).
2. **Hard budget** (count with `scripts/check.py`, never by eye):

   | Part | Max lines | Max drills | Max worked examples | Max why-Qs |
   |---|---|---|---|---|
   | Front matter (title → check-list) | 60 | – | – | – |
   | Highest chapter | 650 | 6 | 4 | 5 |
   | High chapter | 450 | 4 | 3 | 4 |
   | Medium chapter | 300 | 3 | 2 | 3 |
   | Skim chapter | 150 | 2 | 1 | 2 |
   | Formula sheet chapter | 150 | – | – | – |
   | **Full review total** | **4,000** | | | |
   | **Single-chapter file total** | **800** | +2 drills over its priority row | | |

   If the quotas add up to more than 4,000, **demote** chapters. Never raise the cap.
   - The companion past-exams file is uncapped for past questions; its mock is ≤ 350 lines.
   - A drill is one `#### P<ch>.<n>` heading. An MMCQ set of 3–5 related questions under one heading counts as one drill.
3. **Question ledger.** Before writing any drill, worked example or mock question, check `_review-build/ledger.md`.
   - Each entry records the *skill tested* (e.g. "2-class 1-D Gaussian, unequal priors → threshold").
   - A new item must test a skill that isn't in the ledger yet, or be an explicitly harder variant. Fill the *Variant of* column and say how it's harder.
   - Append the entry right after writing the item. Write "or" instead of a raw `|` in ledger cells (or escape it as `\|`).
4. **Exam-pattern mapping.** Every drill cites the past-exam question type it mirrors (`*mirrors Sp25 Q2*`). If no past question fits, tag it `*Predicted format*`. At most ~20% of drills in a chapter can be Predicted format (100% when no past exams exist).
5. **No re-solving.** A past-exam question is solved once, in the companion file. Review chapters only *link* to it.
6. **Main agent writes all prose, one chapter at a time.** Subagents may only gather facts (locate files, transcribe a PDF page) or run verification scripts. Never split chapters across parallel writers: they can't see each other's ledger, which is how CMPS403 got its repeats.
7. **Replace, never append.** Re-runs rewrite the target chapter in place within its quota. No "Extra drills" or "More practice" sections bolted on later. Keep a `.vN` backup only if the user asks.
8. **Verify** every numeric or algorithmic answer with a stdlib-only Python script.
   - Write each script to a file in the scratchpad `verify/` folder (inline heredocs break on quotes) and run it as `python -I -X utf8 script.py`. `-I` ignores `PYTHON*` env vars, so `PYTHONIOENCODING` does nothing; `-X utf8` stops `ε`/`→` from crashing on Windows.
   - For big objects (e.g. a 20–38-state Thompson NFA or a subset-construction table), the script may generate the table that goes into the notes. Write the explanation yourself.
   - List anything that couldn't be machine-checked in the final report.
9. Follow the course `CLAUDE.md`: AI-written suffix `.notes.md`, never edit instructor files, the venv rules, and never present AI content as instructor fact.

## Format shift (announcement ≠ past papers)
When the announcement changes the format the past papers used (e.g. written → MCQ/MMCQ, or "theory MMCQ, problems written"):
- Follow the announcement for the question **type**. Keep the past papers as the reference for **topics, difficulty and data shape**.
- A drill that converts a past question to the new type is tagged `*mirrors F25 Q1 (converted to MMCQ)*` and counts as mirrored, not Predicted.
- The companion still solves the past questions in their original form. The mock uses the announced format.
- State the shift in *How to read this* and in the outline's format profile.

## Modes
- **Full**: every in-scope chapter + formula sheet → `<Course>/<Exam>/<Exam> Review.notes.md`.
- **Single chapter**: `<Course>/<Exam>/<Exam> Review - Ch<N> <Title>.notes.md`. Standalone: mini front matter (title, scope line, disclaimer, How to read, chapter-only check-list), the chapter, then a chapter formula box. Use the **same** `<a id="chN">` anchors, heading text and drill IDs it would have in the full review, so it can later be pasted in unchanged.
- `<Exam>` is the user's word: `Midterm`, `Final`, `Quiz 2`, etc. Ask if unclear. Reuse an existing `<Exam>` folder if one exists (e.g. `Midterm/` or `Midterms/`), otherwise create `<Course>/<Exam>/`.

## Workflow

### Step 1: Discover (read-only, targeted)
- Read the course `CLAUDE.md` (syllabus table, layout).
- **Mastery source:** the newest `Sessions/*.md` that has a `## Mastery` block. If CLAUDE.md says otherwise (e.g. "no Mastery block yet"), the log wins; mention the mismatch at the gate.
- List the source files: lecture `.md` conversions (prefer them over PDFs), sheet `.md` + solutions, tutorials/labs only if in scope, and past exams (pdf/docx/md in the exam folder or wherever the user points). Files whose names suggest AI-made practice material are *not* past exams; mention them at the gate.
- If `<Exam>/_review-build/` exists, read `outline.md` and `ledger.md` and reuse the `pastexams/` transcriptions.
- While discovering, collect every question for the user (scope, mastery, mode, conflicts, gaps). **Don't ask yet**: they all go into the single gate in Step 4.

### Step 2: Transcribe past exams
For each past paper, write `_review-build/pastexams/<sem>.md` containing:
- every question verbatim, marks if shown, question type (MCQ/MMCQ/written/derivation/calculation) and topic tags;
- who wrote any solution (instructor / TA / student / none). Student solutions can contain slips, so never trust them blindly;
- for `.docx`, the margin comments as well as the body: read `word/comments.xml` with `zipfile`. Comments often hold alternative answers or corrections;
- unclear parts marked `[illegible]` or `[?]`.

### Step 3: Outline
Write `_review-build/outline.md` from `references/outline-template.md`:
- **Format profile**: question types, typical marks, number of parts, notation, what the most recent 1–2 semesters changed, and any *Format shift*.
- **Topic weights**:
  1. **Share per paper:** each topic's share of the paper's marks. With no marks, every question gets an equal share and sub-parts split their question's share.
  2. **Average per semester:** several papers in one semester (e.g. Main + Credit) are averaged into one semester column.
  3. **Recency weighting:** latest semester ×2, the previous ×1.5, each older semester ×1. Score = weighted sum ÷ sum of weights, as a %.
  4. **Base priority:** ≥ 25% → Highest, 10–25% → High, 3–10% → Medium, < 3% → Skim.
  5. **Announcement:** a topic it explicitly includes is at least Medium, and one it excludes is dropped.
  6. **Mastery (relative):** rank the in-scope topics by mastery. Only topics *weaker than the median* move up one level; ties with the median don't move. If every topic has the same rating, nothing moves. This keeps the priorities saying what to study first.
  7. **Highest cap:** at most ~40% of the chapters can be Highest. If more qualify, keep the top scores and demote the rest to High.
  8. **Why column:** record every change from the base priority in the chapter plan's *Why* column.
- **Chapter plan**: number every chapter including the formula sheet (no letters). Columns: chapter → sources → priority → line/drill quotas → linked past questions → why. Show the quota sum against the cap.
- **Conflicts** (lecture vs sheet vs past solution) and **gaps** (unsolved or illegible past questions, missing papers).

### Step 4: **Gate** (the only interactive stop)
Show the chapter plan as a compact table, the format profile in 3–5 bullets, and *all* collected questions in one AskUserQuestion round:
- scope confirmation (and an offer to paste the announcement);
- the Mastery table to correct (never assume a level);
- mode;
- format decisions, conflicts and gaps;
- optionally, whether to add draw.io figures (default: no, Mermaid only). See *Optional: draw.io figures*.

If the user answers only some of them, use sensible defaults for the rest and record them in the outline. Write nothing else before approval.

### Step 5: Write the companion `<Exam> Past Exams.notes.md`
Use `references/template.md` § Companion.
- Solve every past question fully (450 solution style) and tag its provenance: *instructor-solved*, *student solution, corrected*, or *AI-solved*.
- When you correct a student slip, say what was wrong in one line.
- Add a ledger entry for each question.
- Then write the **mock exam**: copy the layout and marks of the **most recent** paper (or the announced format after a shift), and lean the topic choice toward what the last 2 semesters examined. Every mock question is new (ledger-checked). Solutions go in `<details>`.

Doing past exams first means the ledger already holds every real question before any drill gets written.

### Step 6: Write the review, chapter by chapter
For each chapter (template in `references/template.md`):
1. Re-read only that chapter's lecture/sheet sections.
2. Write recap sections with slide refs `(LecNN slides a-b)`. Depth depends on mastery: solid → a "one screen" table; shaky → build up from the lecture.
3. In order:
   - Must memorize box;
   - worked examples: sheet problems closest to past-exam types first; list the rest as "also see Sheet N Qx";
   - drills;
   - why-Qs;
   - a **Past-exam questions on this topic** line linking into the companion file.
4. Run `python -I -X utf8 scripts/check.py <file> --outline <outline.md> --ledger <ledger.md>` and fix every FAIL **before** starting the next chapter. Over quota: trim recap prose first, then Warm-up drills. Never trim Exam-level drills that map to past questions.

Then write the formula sheet (one entry per formula, linking back to its section; no re-derivation), the TOC (Chapter | Topic | Priority | New drills; one row per chapter), *How to read this* and *Check these against the slides*.

### Step 7: Finish
- `check.py` on the review and the companion must PASS. On top of the budget checks, it catches:
  - `|` inside backticks or `$...$` in table rows, which splits the cell: escape it as `\|` or move the expression out of the table;
  - CRLF line endings;
  - Mermaid labels that break the renderer-safe rules (see Style).
- If `mmdc` is on PATH, also run `mmdc -i <file> -o <scratchpad>/out.md` and fix any block it rejects.
- `python -I -X utf8 scripts/inline.py "<file>"` → writes `<name> (answers inline).notes.md` for both files.
- Fill the outline's *Actuals* table.
- Report:
  - file paths;
  - line count vs cap per chapter, and drill/MMCQ counts;
  - what was machine-checked and what wasn't;
  - student slips corrected;
  - the check-list items the user should verify against the slides.

## Style (from CMPS450, keep it consistent)
- Plain, short sentences; no filler or motivational padding. Define each term on first use in a chapter.
- **Drills:** heading `#### P<ch>.<n> `[Warm-up|Exam-level|Stretch]` Title`, then the mirror line `*mirrors Sp25 Q2*` or `*Predicted format*`.
- **Solutions:**
  - open with `<details><summary><b>Solution</b></summary>`, then a blank line;
  - part-by-part `**(a)** ...` working with short inline reasons;
  - a `**Answer:** ...` line, then an optional `> **Trap:** ...`;
  - a blank line, then `</details>`.
- **MCQ/MMCQ** (only when the past exams or the announcement use them): options A–D. The answer block explains why each option is ✓ or ✗ and names the mistake each distractor comes from. MMCQ means "select all that apply", and the correct set can be a single option.
- **Why-Qs:** `**W<ch>.<n>** question`, then `<details><summary><b>Answer</b></summary>` with 1–3 sentences.
- **Callouts:** `> **Key Idea:**`, `> **Trap:**`, `> [!IMPORTANT]`, `> [!NOTE]`, `> ⚠ **Check:**`.
- **Provenance tags:** *real past exam*, *instructor-solved*, *AI-completed*, *Predicted format*, *(beyond slides)*.
- **Mermaid:** at most one overview per chapter, using the 450 classDefs (`entry/core/data/out`). Renderer-safe rules (VS Code's preview is stricter than `mmdc`, so passing `mmdc` is not enough):
  - prefix node ids per diagram (`d1_A`, `d2_A`), so ids never collide across diagrams on one page;
  - quote every label, using plain ASCII only: `eps`, `alpha`, `->`, `>=`; no `ε α β → ≥`;
  - no `|` inside a node label (write "or" or a comma); edge labels use `-->|"text"|` only;
  - no label line that starts like Markdown (`1.`, `-`, `+`, `*`, `#`, `>`): write "Step 1: ...", "and ...";
  - no `[ ]` inside labels (use `( )`).
- **LaTeX:** `$...$` / `$$...$$`.
- **Line endings:** files must be **LF**, not CRLF. CRLF stops Mermaid rendering in VS Code. In Python write with `open(p, "w", encoding="utf-8", newline="\n")`; `Path.write_text` turns `\n` into CRLF on Windows. Never write the notes through PowerShell `Set-Content`/`Out-File`.
- **Tables:** never put a raw `|` inside a table cell (regex alternation, `$|x|$`, grammar alternatives). Escape it as `\|`.
- **Chapters:** anchor `<a id="chN"></a>` above `## Chapter N — Title`. Separate sections with `---`.

## Optional: draw.io figures with LaTeX

Off by default. **If the user asks for draw.io figures or picks them at the gate**, read `references/drawio-latex.md` and follow it, exporting with `scripts/drawio_export.py`.
- They do not replace or count against the one Mermaid overview per chapter.
- Their embed lines count toward the line budgets.
- A figure that reveals an answer goes inside that solution's `<details>`.

## Edge cases
- **No past exams:** sheets + announcement set the format. Every drill gets `*Predicted format*` (run check.py with `--no-past`). The companion holds only the mock. Say so at the gate.
- **A single past paper:** note in *How to read this* that the format evidence is thin.
- **Past exam in a different language, a scan, or unreadable handwriting:** transcribe what you can, mark unclear parts `[illegible]`, and list them at the gate. Without a PDF renderer, reuse existing transcriptions and keep their `[?]` marks.
- **Existing review from before this skill:** treat it as a source, not a base. Seed the ledger from every question-like item it has (drills, MCQ banks, side practice files), one line each, so new drills don't repeat them.
