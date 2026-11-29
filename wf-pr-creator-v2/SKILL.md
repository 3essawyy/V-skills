---
name: wf-pr-creator-v2
description: End-to-end Pull Request packaging, chronological thread-comment revision updates, documentation generation, and autonomous GitHub Enterprise dispatch with interactive green-light gate. Audits commit history hygiene, decomposes git diffs into file-by-file rationales, detects single/multi-repo topologies, generates standardized Markdown PR documentation under docs/PRs/, prompts for explicit user approval, and automatically pushes branches and dispatches PRs or thread comments via GitHub CLI (`gh`). Use when preparing, packaging, reviewing, updating, or drafting Pull Requests (e.g., "create PR", "make PR", "package PR", "draft PR", "prepare PR", "PR workflow", "revision comments", "update PR description", "dispatch PR").
---

# PR Creator & Revision Thread Workflow (`wf-pr-creator-v2`)

A structured, end-to-end workflow skill for auditing, packaging, drafting, and **programmatically dispatching** enterprise-grade Pull Requests across single-repo, multi-repo, and decoupled architectures, with **chronological thread-comment revision management**.

---

## 🧭 Workflow Lifecycle

```
[Phase 1: Discovery & Mode Detection] ──► Detect Fresh PR Mode vs Revision Thread Mode
                  │
[Phase 2: Git Hygiene & Commit Audit] ──► Audit commit history, flag WIP, verify target
                  │
[Phase 3: Diff & Delta Decomposition] ──► Full diff (Fresh) OR Review Delta diff (Revision)
                  │
[Phase 4: Synthesis & Living Document]──► Canonical 5-Section Core + Appended Revision Blocks
                  │
[Phase 5: Output & Storage in docs/]  ──► Save to docs/PRs/*.md & emit GitHub compare URLs FIRST
                  │
[Phase 6: Green-Light Gate & Dispatch]──► ask_user approval ──► git push + gh pr create / comment
```

---

## Phase 1: Environment, Topology & Mode Detection

Before analyzing changes, determine the workspace structure, target upstream branch, and operating mode:

1. **Topology Detection:**
   * **Single Repository:** The workspace root contains `.git/`.
   * **Multi-Repo / Decoupled Triad / Submodules:** Subdirectories contain their own independent `.git/` directories (e.g., orchestrator, assertion engine, configuration).
   * *Action:* If multi-repo is detected, iterate through all modified sibling repositories and generate isolated PR packages for each active branch.

2. **Branch Resolution:**
   * Current working branch: `git branch --show-current`
   * Target base branch: Default to `dev` or `main`/`master` unless specified by user.
   * Remote tracking: Verify `git fetch origin <target_branch>`.

3. **Operating Mode Detection (Fresh vs. Revision):**
   * Inspect existing PR documentation paths (e.g., `docs/PRs/`, `docs/TCs/<Feature>/`, or workspace root).
   * **Mode A (Fresh PR Mode):** No previous PR documentation exists for this feature. Proceed with standard canonical 5-section synthesis and dispatch via `gh pr create`.
   * **Mode B (Revision Thread Mode):** An existing PR document exists (e.g., post-review fixes, mentor comments, subsequent commits). Trigger the **Revision Thread Engine** (Phase 4B) to append concise revision delta notes at the bottom of the living document and post a thread comment via `gh pr comment`.

---

## Phase 2: Git Hygiene & Commit Squashing Audit

Clean, atomic conventional commits prevent upstream merge clutter and maintain audit traceability.

1. **Inspect Commit History:**
   * Run: `git log origin/<target_branch>..HEAD --oneline`
2. **Audit Checkpoints:**
   * **WIP / Personal Tags:** Check for developer tags (e.g., `kt(...)`, `test(...)`, `wip`, `temp`, `debugging`).
   * **Intermediate Churn:** Check for repetitive patch commits (e.g., `Updated regex`, `fix typo`, `revert`).
3. **Hygiene Action:**
   * If commit history contains intermediate noise, advise the user and offer a clean soft-reset:
     ```bash
     git reset --soft origin/<target_branch>
     ```
   * Formulate a single atomic Conventional Commit message:
     ```text
     <type>(<scope>): <concise imperative headline>
     - Detailed change bullet 1
     - Detailed change bullet 2
     ```
   * **Descriptive Scopes Mandate:** The `<scope>` MUST be specific, descriptive, and feature-focused rather than generic or overly broad.
     - ❌ **Forbidden generic scopes:** `feat(orchestrator)`, `feat(foss)`, `fix(ci)`, `refactor(core)`.
     - ✅ **Descriptive scopes:** `feat(foss-project-creation)`, `feat(pip)`, `feat(event-driven-poc)`, `fix(jwt-cookie-expiry)`.
   * *Mandate:* Always ask or confirm before executing commit commands.

---

## Phase 3: Diff Decomposition & Rationalization

Analyze code changes to build meaningful technical documentation:

1. **Diff Scope by Mode:**
   * **Fresh Mode:** Analyze full diff against target: `git diff --stat origin/<target_branch>..HEAD`
   * **Revision Mode:** Isolate the **Review Delta**:
     `git diff <previous_reviewed_commit>..HEAD` to identify specifically what was modified in response to reviewer comments.
2. **Categorize Changes by Architectural Layer:**
   * **Core Logic / Application Code:** Production functionality, algorithms, class abstractions.
   * **Test Suites / Mediators / Assertions:** Verification scripts, fixtures, assertion builders.
   * **Configuration & CI/CD Pipelines:** Jenkinsfiles, GitHub Actions, parameters, CSV suites, JSON criteria.
   * **Environment & Metadata:** `.gitignore`, dependencies, build configs.
3. **Decompose Every File:**
   For every changed file, explicitly answer:
   * **What Changed:** Specific methods, parameters, selectors, or regexes modified.
   * **Why:** The architectural driver, defect root cause, or contract specification requiring the change.

---

## Phase 4A: Canonical 5-Section PR Core

Every fresh Pull Request maintains a cumulative 5-section core reflecting the total state of the feature:

1. **🎯 Executive Overview & Architectural Context:** High-signal executive summary of the problem, motivation, runtime workflow, and architectural solution.
2. **🚧 Target Branch & Dependencies:** Explicitly state the target base branch (e.g., `dev`, `develop`, `master`, or custom feature branch) and document any preceding branches, sibling PRs, or backend deployments required before merging/testing.
3. **📂 Detailed File-by-File Changes:** Bulleted breakdown of every modified/new file with "What Changed", "Why", and illustrative code snippets.
4. **🔗 Verification Evidence & Test Execution Report:** Verifiable proof of success (Jenkins master job URLs, build numbers, HTML report links, and unit test pass counts).
5. **⚠️ Post-Merge Action Required:** Explicit operational tasks required immediately after merge (e.g. repointing test scripts back to `-b dev`, feature flag activations, or `"None. Zero downstream migration required."`).

---

## Phase 4B: The PR Revision Thread Engine (Iterative Review Rounds)

When a Pull Request undergoes iterative review rounds ($R1 \rightarrow R2 \rightarrow R3$), **never rewrite or erase previous review history**, and **never modify the initial PR description on GitHub**. Instead, follow the **Thread-Appended Revision Methodology**:

```
┌────────────────────────────────────────────────────────────────────────┐
│             SINGLE LIVING PR DOCUMENT & THREAD ARCHITECTURE            │
├────────────────────────────────────────────────────────────────────────┤
│  ## 🎯 Executive Overview & Architectural Context                      │
│  ## 🚧 Target Branch & Dependencies                                    │
│  ## 📂 Detailed File-by-File Changes                                   │  <-- INITIAL PR BODY (FROZEN ON GITHUB)
│  ## 🔗 Verification Evidence & Test Execution Report                   │
│  ## ⚠️ Post-Merge Action Required                                       │
│  ──────────────────────────────────────────────────────────────────    │
│  <!-- REVISION THREAD COMMENTS (Appended Chronologically at Bottom) --> │
│                                                                        │
│  ## 📢 Review Revision Notes (Revision R1 — YYYY-MM-DD)                │  <-- POSTED AS PR COMMENT ON GITHUB
│  **Latest Commit:** `sha1` (`commit msg`)                              │      (Initial PR description left intact)
│  **Review Feedback Addressed:** ...                                    │
│  1. Component Fix (Defect -> Fix -> PR Cross-Alignment)                │
│  2. Verification & Rerun Parameters                                    │
│                                                                        │
│  ## 📢 Review Revision Notes (Revision R2 — YYYY-MM-DD)                │  <-- POSTED AS NEW PR COMMENT ON GITHUB
│  **Latest Commit:** `sha2` (`commit msg`)                              │      (Chronologically follows R1)
│  ...                                                                   │
└────────────────────────────────────────────────────────────────────────┘
```

### Revision Rules & Protocol:
1. **Initial Body Immutability Law:** The initial PR description on GitHub is **NEVER** overwritten or updated via `gh pr edit`. It remains permanently intact as the baseline architectural record of the feature.
2. **Single Living Document Law:** Local markdown documentation under `docs/PRs/PR_<REPO>_<FEATURE>.md` acts as the single living document for the entire PR lifecycle. New revision notes are appended chronologically to the very bottom of the file under a horizontal divider (`---`).
3. **Thread-Comment Dispatch:** Each revision round is posted exclusively as a **new comment in the PR discussion thread** via:
   ```powershell
   gh pr comment <pr_number> --body-file "<path_to_revision_snippet.md>"
   # or
   gh pr comment <pr_number> --body "<concise_revision_markdown>"
   ```
4. **Concise Delta Schema:**
   Every revision comment is lightweight, high-signal, and strictly focused on what changed in response to the review:
   * **Header:** `## 📢 Review Revision Notes (Revision R<N> — YYYY-MM-DD)`
   * **Latest Commit:** `<short-sha>` and `<commit-message>`.
   * **Review Feedback Addressed:** Concise summary of the review comments, mentor questions, or testing failures resolved.
   * **Numbered Itemized Changes:**
     * **Defect / Comment:** The exact issue flagged during review.
     * **Fix / Resolution:** The surgical code modification and technical rationale.
     * **PR Cross-Alignment:** (If applicable) If touching shared framework files (e.g. shared pipeline, common utilities), explicitly document alignment across sibling PRs to guarantee zero merge conflicts.
   * **Verification & Rerun Parameters:** Exact job name, test suite, and parameter overrides needed to re-verify the fix.
5. **No Redundant Repetition:** Do NOT repeat the entire cumulative PR core inside the comment; reviewers only want to see the concise delta.

---

## Phase 5: Output & Storage in docs/ (Markdown First Mandate)

**MANDATE:** Always persist the complete Pull Request markdown document to disk **BEFORE** asking for the green light to dispatch.

1. **Local Markdown File Storage:**
   Write or update the permanent markdown record following project convention:
   * **Pattern A (Dedicated PR Folder):** `docs/PRs/ORCH/PR_ORCHESTRATOR_<FEATURE>.md` or `docs/PRs/ASSERT/PR_ASSERTION_ENGINE_<FEATURE>.md`
   * **Pattern B (Test Case Folder):** `docs/TCs/<FeatureName>/PR_<REPO>_<FEATURE>.md`
   * **Pattern C (Standard Docs):** `docs/PRs/PR_<REPO>_<FEATURE>.md`
   * *Mandate:* Do **NOT** include the PR title as an `H1` at the top of the markdown file. Begin directly with `## 🎯 Executive Overview & Architectural Context`. The title is supplied separately via `--title` during `gh pr create` to prevent duplication on GitHub.
2. **Terminal Presentation:**
   * Output the complete, copy-pasteable Markdown document inside monospace code fencing in the chat response.
3. **Dispatch Preview:**
   * Emit direct, clickable GitHub compare URLs:
     `https://<server>/<org>/<repo>/compare/<target_branch>...<source_branch>?expand=1`
   * Display the target repository, source branch, and target base branch.

---

## Phase 6: Interactive Green-Light Gate & Autonomous Dispatch

Once the Markdown document is created/updated on disk and presented in chat, trigger the programmatic creation gate.

### 1. The Green-Light Gate Protocol (`ask_user`)
The agent **MUST NEVER** execute `git push` or dispatch a PR without explicit user confirmation. Always prompt via `ask_user`:

* **Mode A (Fresh PR Creation):**
  ```yaml
  header: "PR Dispatch"
  type: "yesno"
  question: "Pull Request document generated at '<path/to/docs/PRs/PR_xxx.md>'. Ready to push '<branch>' and dispatch this PR to '<target_branch>' on GitHub?"
  ```
* **Mode B (Revision Thread Comment):**
  ```yaml
  header: "PR Comment"
  type: "yesno"
  question: "Revision R<N> note appended to '<path/to/docs/PRs/PR_xxx.md>'. Ready to push '<branch>' and post revision comment to PR #<pr_number> on GitHub?"
  ```

### 2. Autonomous Execution on Green Light ("Yes")
When the user confirms "Yes", execute the following sequence:

1. **CLI Resolution:**
   * Check if `gh` is in PATH. If not, fallback to `"C:\Program Files\GitHub CLI\gh.exe"`.
2. **Push Feature Branch:**
   ```powershell
   git push -u origin <current_branch>
   ```
3. **Dispatch to GitHub:**
   * **Mode A (Fresh PR Creation):**
     ```powershell
     gh pr create --repo <org>/<repo> --base <target_branch> --head <current_branch> --title "<conventional_title>" --body-file "<path/to/docs/PRs/PR_xxx.md>"
     ```
   * **Mode B (Revision Thread Comment on Existing PR):**
     ```powershell
     # Post revision delta as a comment directly to the PR thread
     gh pr comment <pr_number> --body-file "<path_to_revision_snippet.md>"
     # or pass body text directly:
     gh pr comment <pr_number> --body "<concise_revision_markdown>"
     ```
     *(Note: The initial PR description is left completely intact; no `gh pr edit` is performed on the body).*
4. **Capture Telemetry & Live URL:**
   * Parse the resulting live GitHub PR URL or comment link from stdout (e.g. `https://github.com/<org>/<repo>/pull/<id>#issuecomment-<id>`).
5. **Context Bank Synchronization:**
   * Update the active project card in `docs/tasks/open/TASK-XXX_*.md`:
     * Update frontmatter `status:` to `READY_FOR_PR` or `READY_TO_MERGE`.
     * Append the live PR/comment link under `## 🔗 Verification & Artifacts`.
   * Update the status column in `docs/tasks/README.md`.
6. **User Output:**
   * Report the live PR / comment URL with direct hyperlink and status confirmation.

### 3. Handling User Adjustments ("No")
If the user answers "No":
* Halt execution immediately without pushing branches or contacting GitHub.
* Ask what adjustments are needed (e.g., diff tuning, title refinement, or extra checklist items).
