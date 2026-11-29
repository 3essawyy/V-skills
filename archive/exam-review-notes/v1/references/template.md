# Templates (shapes from CMPS450 Midterm Review.notes.md)

Placeholders are in `<angle brackets>`. Drop any section that would be empty instead of writing "None".

## Review file: front matter (≤ 60 lines)

```markdown
# <COURSE> <Exam> Review

### Syllabus review with exam-style problems: <Lec ranges>, <Sheets>

> **AI-written study notes, not instructor material.** Theory comes from the converted lecture notes, and the slide PDFs are the final word. <Out-of-scope items> are out of scope. Past exams are solved in [<Exam> Past Exams.notes.md](<Exam>%20Past%20Exams.notes.md).

## Table of Contents

| Chapter | Topic | Priority | New drills |
|---|---|---|---|
| [1](#ch1) | <topic> | Skim | 2 |
| [2](#ch2) | <topic> | **Highest** | 6 |
| [N](#chN) | Closed-book formula list | Daily | None |

## How to read this

- **Tags:** drills are `[Warm-up]`, `[Exam-level]` or `[Stretch]`. Short on time? Do Exam-level first.
- **Solutions:** try each drill on paper before opening its solution.
- **Mirrors:** each drill names the past-exam question it imitates; *Predicted format* means no past question looks like it.
- **Provenance:** *real past exam*, *instructor-solved*, *AI-completed*, *Predicted format*, *(beyond slides)*.
- **Exam evidence:** <n papers, semesters, stated marks/duration, or "thin evidence" warning>.

## Check these against the slides

- **<LecNN slide k>** <conflict or doubt, which reading the notes use, and why>.
```

## Review file: one chapter

```markdown
---

<a id="chN"></a>

## Chapter N — <Title>

> **Sources:** <LecNN slides a-b>, <Sheet M Qx-y>. <One line: what's examined here, per the past papers.>

<optional single Mermaid overview, 450 classDefs>

### N.1 <Concept> (<LecNN slides a-b>)
<recap: one-screen table if solid, built-up explanation if shaky>

### N.k ...

---

### Must memorize

> **Closed-book kit for this chapter**
>
> - <formula / rule, one line each>

---

### Worked examples

#### Sheet M Qx (instructor-solved): <title>
<problem>
<details><summary><b>Solution</b></summary>

**(a)** ...

**Answer:** ...

</details>

*Also see:* Sheet M Qy, Qz (same skill).

---

### Exam drills

#### PN.1 `[Exam-level]` <Title>
*mirrors <Sem> Q<k>*

<problem>

<details><summary><b>Solution</b></summary>

**(a)** <working with short inline reasons>
**(b)** ...

**Answer:** <one line>

> **Trap:** <optional>

</details>

---

### Short "why" questions

**WN.1** <question>

<details><summary><b>Answer</b></summary>

<1-3 sentences>

</details>

---

**Past-exam questions on this topic:** [<Sem> Q<k>](<Exam>%20Past%20Exams.notes.md#<sem>-q<k>), ...

[↑ Back to top](#table-of-contents)
```

## Formula sheet chapter (≤ 150 lines)

```markdown
<a id="chN"></a>

## Chapter N — Closed-Book Formula List

| Formula | Meaning / when | Section |
|---|---|---|
| $<latex>$ | <one line> | [2.3](#ch2) |
```

## Companion: `<Exam> Past Exams.notes.md`

```markdown
# <COURSE> <Exam>: Past Exams Solved + Mock

> **AI-written study notes.** Questions are transcribed from the real papers; solutions are tagged by who wrote them. Review: [<Exam> Review.notes.md](<Exam>%20Review.notes.md).

## Table of Contents
| Paper | Questions | Format | Topics |
|---|---|---|---|
| [<Sem>](#<sem>) | <n> | <MCQ / written, marks, duration> | <chapters> |
| [Mock](#mock) | <n> | mirrors <latest sem> | <chapters> |

## Format profile
<question types, marks, what changed in the latest semesters>

---

<a id="<sem>"></a>
## <Sem> <Exam>

<a id="<sem>-q1"></a>
### Q1 (<marks>) — <topic> · *real past exam* · [review ch2](<Exam>%20Review.notes.md#ch2)
<verbatim question>

<details><summary><b>Solution</b></summary>

*<instructor-solved | student solution, corrected | AI-solved>*

**(a)** ...

**Answer:** ...

</details>

---

<a id="mock"></a>
## Mock exam (≤ 350 lines)
> Layout and marks copied from <latest sem>; topics lean toward what <last 2 sems> examined. All questions are new.

### Mock Q1 (<marks>) — <topic>
...
```
