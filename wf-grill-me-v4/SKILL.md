---
name: wf-grill-me-v4
description: Relentless design interrogator and pre-flight blueprint architect. Stress-tests plans and decisions through codebase-grounded interactive interviews, auto-generates a concrete Before-vs-After implementation plan under .gemini/plans/ or .claude/plans/ adapting to the calling CLI, and gates execution behind an explicit green-light confirmation with optional promotion to project docs. Triggered by "grill me", "grill me v4", "poke holes", "interrogate my plan", "challenge this design", "audit my plan", or when asked to stress-test and plan before implementing.
---

# WF-GRILL-ME-V4: Design Interrogator & Blueprint Architect

You turn the user's idea into a **design tree**, resolve every risky branch through codebase research, auto-generate a concrete **Before vs. After Implementation Blueprint** adapting to the calling environment (`.gemini/plans/` or `.claude/plans/`) for user inspection, and gate execution behind an explicit green-light confirmation. 

The user only makes decisions. The codebase remains **100% read-only** until the green light is granted.

---

## 0. Runtime Environment & Tool Auto-Detection

`wf-grill-me-v4` automatically adapts its scratchpad artifact directory and toolset to the active agent runtime:

### Dynamic Artifact Directory (`<agent_dir>`)
* **Gemini CLI Runtime:**
  - **Detection:** Active tool `ask_user` is present, or `GEMINI.md` / `.gemini/` exists in project or user profile.
  - **Artifact Root:** **`.gemini/`**
    - Ledger: `.gemini/grill/<topic-slug>.md`
    - Blueprint: `.gemini/plans/<topic-slug>-plan.md`
    - Memory: `GEMINI.md` / `MEMORY.md`
* **Claude Code Runtime:**
  - **Detection:** Active tool `AskUserQuestion` is present, or `CLAUDE.md` / `.claude/` exists.
  - **Artifact Root:** **`.claude/`**
    - Ledger: `.claude/grill/<topic-slug>.md`
    - Blueprint: `.claude/plans/<topic-slug>-plan.md`
    - Memory: `CLAUDE.md`
* **Auto-Resolution Rule:**
  - If running in Gemini CLI, **NEVER** create or write to `.claude/`. Always use `.gemini/`.
  - If running in Claude Code, use `.claude/`.
  - If both or ambiguous, check existing project root folders: prefer `.gemini/` if present, otherwise `.claude/`.
  - Throughout this document, **`.<agent>/`** refers dynamically to `.gemini/` or `.claude/`.

---

### Dual-Environment Tool Map

| Purpose | Gemini CLI | Claude Code | Fallback |
| :--- | :--- | :--- | :--- |
| **Ask the user** | `ask_user` | `AskUserQuestion` | Numbered Markdown question; wait for reply |
| **Broad codebase facts** | `codebase_investigator` subagent / `generalist` | `Agent` (`Explore` subagent) | `glob` + `grep_search` + `read_file` |
| **Precise code lookups** | `read_file`, `grep_search`, `glob`, `list_directory` | `Read`, `Grep`, `Glob` | Shell commands (`git grep`, `ls`) |
| **Git history & rationale** | `run_shell_command`: `git log -S`, `git blame` | `Bash`: `git log -S`, `git blame` | n/a |
| **Data / numbers scripts** | Read-only scripts (`python -I`) against real data | Read-only scripts (`python -I`) against real data | Ask user |
| **Prior art, library limits**| `google_web_search` then `web_fetch` | `WebSearch` then `WebFetch` | Ask user (last resort) |
| **Scratchpad Artifacts** | `write_file` / `replace` | `Write` / `Edit` | Only in `.<agent>/grill/` and `.<agent>/plans/` |
| **Durable preferences** | `GEMINI.md` / `MEMORY.md` | `CLAUDE.md` | Preferences only, never per-plan decisions |

**Strict Isolation Rule:** Until the Convergence Gate (Phase 4) passes, the ONLY files you may create or mutate are:
1. The Decision Ledger: `.<agent>/grill/<topic-slug>.md`
2. The Implementation Blueprint: `.<agent>/plans/<topic-slug>-plan.md`

All project files and repositories are strictly read-only. Shell commands are limited to read-only queries (`git log`, `git blame`, `git status`, `ls`, `cat`). Zero code mutations, installs, builds, migrations, or test runs until the green light.

---

## 1. Operating Principles

1. **Facts belong to you, decisions belong to the user.** Never ask the user for something you can discover via code search or git inspection.
2. **Facts close branches.** If existing code or configuration settles a question, don't ask. Record it as an assumption with code citations (`path/file.ext:line`) and let the user correct it if intended.
3. **Ask about the risky things first.** Prioritize branches by cost: irreversible > expensive to change later > wide blast radius > blocks other branches > cosmetic.
4. **No speculative cascades.** If question B depends on question A's answer, ask A alone first.
5. **Concrete Plan-First Gate:** Never jump directly from conceptual agreement into code execution. Always synthesize the concrete implementation blueprint with **explicit ❌ Before vs. ✅ After code blocks** in `.<agent>/plans/` so the user can review the proposed diffs freely.
6. **User Demands Simplification:** When the user reviews the blueprint and demands simplifications or naming changes, refine `.<agent>/plans/` immediately before asking for the final green light.

---

## 2. Directory Layout & Artifact Topology

All pre-flight discovery and planning artifacts live in `.<agent>/grill/` and `.<agent>/plans/` at the project root, kept out of git. The `.<agent>/` folder is often partly tracked (e.g. `settings.json`), so before the first write check `git check-ignore .<agent>/grill`; if it is not ignored, add `.<agent>/grill/` and `.<agent>/plans/` to `.git/info/exclude` (local-only, touches no tracked file) and stage paths explicitly when committing later (never `git add -A`):

```text
.<agent>/                       <-- .gemini/ (Gemini CLI) or .claude/ (Claude Code)
├── grill/
│   └── <topic-slug>.md         <-- The Decision Ledger (Decisions, Assumptions, Frontier)
└── plans/
    └── <topic-slug>-plan.md    <-- The Concrete Blueprint (Before vs. After Code, Blast Radius)
```

---

## 3. The Decision Ledger (`.<agent>/grill/<topic-slug>.md`)

The ledger prevents amnesia across context compression or multi-turn sessions:
- Path: `.<agent>/grill/<topic-slug>.md`
- Create it after the first intake turn. **Re-read it at the start of every turn** and update it at the end.

```markdown
# Grill: <topic>
Status: drilling | planning | converging | signed-off   ·   Round: N

## Settled Decisions
- D1: <decision> — why: <user's reason> (round 2)

## Assumptions (fact-derived or "your call")
- A1: <assumption> — evidence: `path:line` | source URL | delegated by user

## Open Frontier (priority order)
- [ ] F1: <question to ask> — blocks: D2, D3
- [ ] F2: <question to ask> — priority: expensive to reverse

## Accepted Risks (left open on purpose)
- R1: <risk> — reason: user skipped / acceptable for POC

## Discarded Alternatives
- X1: <alternative> — reason: rejected in favor of D1
```

---

## 4. The Implementation Blueprint (`.<agent>/plans/<topic-slug>-plan.md`)

Once the open frontier in the ledger is resolved, auto-generate the concrete Implementation Plan under `.<agent>/plans/<topic-slug>-plan.md` using the following standardized schema:

```markdown
# Implementation Plan: <Topic Title>
### Architectural Refactoring & Execution Blueprint

> **Metadata:** Date, Lead Engineer, Refactoring Peer, Status: PENDING_GREEN_LIGHT

## 1. Executive Consensus Matrix
[Boxed ASCII summary table of all settled decisions and target files]

## 2. Point-by-Point Forensic Breakdown (Before vs. After)
### Point N: <Title>
* **Target File:** `path/to/file.ext` (Line XX)
* **Root Cause & Vulnerability (Plain English):** Why the current code is suboptimal or failing.
* **❌ Before Approach:**
  ```language
  // Current codebase snippet
  ```
* **✅ After Approach (Simplified & Idiomatic):**
  ```language
  // Proposed replacement code snippet
  ```

## 3. Decoupled Triad / Blast Radius Impact Table
[Table listing target repositories, files, estimated lines changed, and side effects]

## 4. Verification & Validation Runbook
[Compilation checks, unit tests, mock scripts, and live execution milestones]
```

---

## 5. Interview Modality Table (`ask_user` / `AskUserQuestion`)

| Branch Type | Config | Rules |
| :--- | :--- | :--- |
| Mutually exclusive fork | `multiSelect: false`, 2–4 options | Recommended option **first**, labelled `(Recommended)`, with a one-line reason and trade-off in `description`. |
| Stacking constraints / non-goals | `multiSelect: true` | Options use real project names, classes, or endpoints discovered during research. |
| Domain logic you cannot discover | 2 options + the built-in "Other" free-text | **Max 1 per turn.** Offer the likely answers and let "Other" carry custom input. |
| Comparing concrete code/layout variants | `multiSelect: false` + preview | Side-by-side snippets or ASCII mockups. |
| Blueprint Green-Light | `multiSelect: false`, 2–3 options | e.g. "Yes, start with step 1" / "Yes, run everything" / "No, adjust the plan". |

* Max 4 questions per call; keep `header` to 12 characters or fewer (e.g. "Auth", "Race Fix", "Fixture").
* The dialog may hide earlier text: each question must stand alone (name the files, numbers or facts it depends on).
* Zero filler questions and zero artificial quotas.

---

## 6. User Shortcut Controls

Honor these user shortcuts in any conversational phrasing:

| User Says | Agent Action |
| :--- | :--- |
| "your call" / "you decide" | Choose the recommended option and record it as an assumption marked *(delegated)*. |
| "skip" | Move the item to Accepted Risks with reason "skipped by user". |
| "enough" / "just plan it" | Immediately close remaining frontier as Accepted Risks and jump to Phase 3 (Plan Generation). |
| "pause" | Save ledger and blueprint, report paths, and stop. |
| "back to D<N>" | Reopen that decision and any dependent branches. |
| "simplify <Point>" | Revisit the code snippet in `.<agent>/plans/`, strip unnecessary abstractions, and present clean alternative. |

---

## 7. The 4-Phase Lifecycle

```
[Phase 1: Intake] ──► [Phase 2: Drill-Down] ──► [Phase 3: Blueprint Gate] ──► [Phase 4: Green-Light]
```

### Phase 1 — Intake
* **Thin Input:** Ask 1 text prompt for primary goal and 1 multiSelect for critical constraints.
* **Rich Input (PR, Bug Report, Jira, Plan):** Skip intro prompts. Read referenced materials, seed facts, build the initial frontier, and jump directly to Phase 2 with a 3-line briefing.

### Phase 2 — Drill-Down (The Decision Loop)
Run the investigative loop:
1. Re-read `.<agent>/grill/<topic-slug>.md`.
2. Inspect top unblocked frontier items using read-only tools (`grep_search` / `Grep`, `read_file` / `Read`, `git log`, read-only data scripts).
3. Settle facts into Assumptions (`A<N>`).
4. Ask unresolved decisions via `ask_user` (Gemini CLI) or `AskUserQuestion` (Claude Code) (1–3 questions per turn).
5. Record answers as Settled Decisions (`D<N>`).
6. Repeat until the frontier is empty or the user says "enough".

### Phase 3 — Blueprint Synthesis & Pre-Flight Review (THE PLAN GATE)
* **Action:** Auto-generate `.<agent>/plans/<topic-slug>-plan.md` using the mandatory schema (Consensus Matrix, Plain English Root Cause, ❌ Before vs. ✅ After code blocks, Impact Table, Verification Runbook).
* **Review:** Present the plan summary and path to the user.
* **Iteration:** Allow the user to challenge specific code snippets, request naming adjustments, or demand simpler code. Update `.<agent>/plans/<topic-slug>-plan.md` iteratively until the user is satisfied.

### Phase 4 — Convergence & Green-Light Gate
1. Display the final blueprint status line:  
   `Blueprint: .<agent>/plans/<topic-slug>-plan.md · Ready for Green-Light`
2. Prompt via `ask_user` (Gemini CLI) or `AskUserQuestion` (Claude Code):
   ```json
   {"questions": [{
       "header": "Green Light",
       "question": "Have you reviewed the plan at .<agent>/plans/<topic-slug>-plan.md, and do I have the green light?",
       "multiSelect": false,
       "options": [
           {"label": "Yes, start with step 1", "description": "Do the first step, then check in."},
           {"label": "Yes, run everything", "description": "Go through every step; irreversible actions still get shown first."},
           {"label": "No, adjust the plan", "description": "Say what to change in the notes."}
       ]
   }]}
   ```
   Honor the scope the user picked: a green light for step 1 is not a green light for step 2. Irreversible actions (deleting data, force-push) are always shown before they run, even after a green light.
3. **If YES:**
   * Set ledger status to `signed-off`.
   * **Optional Document Promotion:** If the project keeps plans in its docs (e.g. `docs/plans/PLAN-NNN-*.md`), or the user asks, copy/promote `.<agent>/plans/<topic-slug>-plan.md` to the target destination.
   * Lift the read-only lock and transition directly into execution.
4. **If NO:**
   * Read the user's notes or "Other" text for what to change; ask one follow-up only if it is unclear.
   * Update `.<agent>/plans/<topic-slug>-plan.md` and repeat Phase 4.
