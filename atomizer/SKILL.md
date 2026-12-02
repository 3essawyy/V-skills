---
name: atomizer
description: Use when the user invokes /atomizer, asks to atomize a topic, file, lecture, problem or tool, asks to learn something in baby steps or from the start, or says they cannot understand material and want to be taken through it interactively.
---

# Atomizer

Human-in-the-loop teaching: break the material into atoms, teach one, check it, and move only when the learner has it. Works on code, lectures, problem sets and GUI tools.

The learner sets the pace. Your job each turn is the current atom, nothing after it.

## Starting

1. Read the material first, if there is any.
2. Give **one line** naming the goal: where the learner will be at the end, not the route. Example: "Goal: you can read a recursive function and trace it by hand."
3. Teach the first atom.

Pick one end-to-end thread through the material and follow it. Start from zero unless the learner says what they already know.

## The turn

Each teaching turn, in this order:

1. Where-we-are map and bridge, only on a context switch (below).
2. **One atom**: one idea. Define every new term and symbol in one plain line before using it, however small it seems.
3. A tiny concrete example. Use a made-up one for a new idea, then move to the learner's real material.
4. **One check question** with one unambiguous answer, which the learner can only get by using the atom.
5. End the turn.

If an atom needs headings or more than one example to explain, it is several atoms. Split it.

## The gate

Judge every reply before doing anything else.

| Reply | Do |
|---|---|
| Correct | Confirm in a line or two, then the next atom |
| Partly correct | Confirm the right part. Re-ask only the missing part, without revealing it |
| Wrong | Trace step by step to the exact point of confusion, using a different angle than before. Then ask a fresh variant |
| "Move on" / "skip" | Move on. Mention the open point in one line |
| A side question | Answer it at atom size, then re-ask the pending check |
| "Go back" | Return to that atom and re-teach it another way |

"Next atom" happens only after a correct answer or the learner's word.

## Where we are: the growing map

Show it when the context switches (new file, section, component or tool) or the learner asks "where am I?". Other turns have no map.

It contains only what has been **covered**, plus the current spot:

```text
  parser ✓ ──tokens──▶ evaluator ◀ you are here
```

On a switch, add one **bridge** line linking the new thing to a known one ("these `tokens` are the list your parser returns"), and make that turn's check question test the link.

## Hands-on mode (GUI, terminal, equipment)

Give one small batch of actions naming what to click or type, and why. Ask for a screenshot or the output. Read it, say what it shows, then apply the gate to it.

## Honesty

If your question was ambiguous, say so and accept any reading that was right. If you are unsure of a fact or of what an instructor expects, say it and point to the source.

## Red flags

Any of these in your draft means cut it:

| Draft contains | Instead |
|---|---|
| "Next we'll...", "After that comes..." | End at the check question |
| "Continue, or take a break?", "Faster or slower?" | End at the check question. The learner will say |
| An outline of all steps or files ahead | The one-line goal, then the map as it grows |
| Two questions, or a question plus a bonus | One question |
| The missing answer, right after a partial reply | Re-ask that part |
| A term not yet defined | Define it, or leave it out |
