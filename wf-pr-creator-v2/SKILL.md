---
name: wf-pr-creator-v2
description: End-to-end Pull Request packaging, iterative revision stacking, documentation generation, and autonomous GitHub Enterprise dispatch with interactive green-light gate. Audits commit history hygiene, decomposes git diffs into file-by-file rationales, detects single/multi-repo topologies, generates standardized Markdown PR documentation under docs/PRs/, prompts for explicit user approval, and automatically pushes branches and dispatches PRs via GitHub CLI (`gh`). Use when preparing, packaging, reviewing, updating, or drafting Pull Requests (e.g., "create PR", "make PR", "package PR", "draft PR", "prepare PR", "PR workflow", "stack PR revisions", "update PR description", "dispatch PR").
---

# PR Creator & Revision Stacker Workflow (`wf-pr-creator-v2`)

A structured, end-to-end workflow skill for auditing, packaging, drafting, iteratively **stacking**, and **programmatically dispatching** enterprise-grade Pull Requests across single-repo, multi-repo, and decoupled architectures.

---

## 🧭 Workflow Lifecycle

```
[Phase 1: Discovery & Mode Detection] ──► Detect Fresh PR Mode vs Revision Stacker Mode
                  │
[Phase 2: Git Hygiene & Commit Audit] ──► Audit commit history, flag WIP, verify target
                  │
[Phase 3: Diff & Delta Decomposition] ──► Full diff (Fresh) OR Review Delta diff (Stacker)
                  │
[Phase 4: Synthesis & Revision Stack] ──► Canonical 5-Section Core + Stacked Revision Blocks
                  │
[Phase 5: Output & Storage in docs/]  ──► Save to docs/PRs/*.md & emit GitHub compare URLs FIRST
                  │
[Phase 6: Green-Light Gate & Dispatch]──► ask_user approval ──► git push + gh pr create/edit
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

3. **Operating Mode Detection (Fresh vs. Stacker):**
   * Inspect existing PR documentation paths (e.g., `docs/PRs/`, `docs/TCs/<Feature>/`, or workspace root).
   * **Mode A (Fresh Creation):** No previous PR documentation exists for this feature. Proceed with standard 4-section canonical synthesis.
   * **Mode B (Revision Stacker Mode):** An existing PR document exists (e.g., post-review fixes, mentor comments, subsequent commits). Trigger the **Revision Stacker Engine** (Phase 4B).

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
   * **Stacker Mode:** In addition to cumulative diff, isolate the **Review Delta**:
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

Every Pull Request maintains a cumulative 5-section core reflecting the total state of the feature:

1. **🎯 Executive Overview & Architectural Context:** High-signal executive summary of the problem, motivation, runtime workflow, and architectural solution.
2. **🚧 Target Branch & Dependencies:** Explicitly state the target base branch (e.g., `dev`, `develop`, `master`, or custom feature branch) and document any preceding branches, sibling PRs, or backend deployments required before merging/testing.
3. **📂 Detailed File-by-File Changes:** Bulleted breakdown of every modified/new file with "What Changed", "Why", and illustrative code snippets.
4. **🔗 Verification Evidence & Test Execution Report:** Verifiable proof of success (Jenkins master job URLs, build numbers, HTML report links, and unit test pass counts).
5. **⚠️ Post-Merge Action Required:** Explicit operational tasks required immediately after merge (e.g. repointing pearl test scripts back to `-b dev`, feature flag activations, or `"None. Zero downstream migration required."`).

---

## Phase 4B: The PR Revision Stacker Engine (Iterative Review Rounds)

When a Pull Request undergoes iterative review rounds ($R1 \rightarrow R2 \rightarrow R3$), **never rewrite or erase previous review history**. Instead, employ the **Revision Stacker Pattern**:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   THE PR REVISION STACK ARCHITECTURE                   │
├────────────────────────────────────────────────────────────────────────┤
│  > ### 📢 Review Revisions & Follow-Up Notes (Revision R3 — Latest)    │  <-- NEWEST REVISION ON TOP
│  > **Latest Commit:** `sha3` (`commit msg`)                            │
│  > **Review Verdict Addressed:** ...                                   │
│  > 1. Component Fix (Defect -> Fix -> PR Cross-Alignment)              │
│  > 2. Verification & Rerun Parameters                                  │
│                                                                        │
│  > ### 📢 Review Revisions & Follow-Up Notes (Revision R2)             │  <-- PREVIOUS ROUND STACKED BELOW
│  > **Latest Commit:** `sha2` (`commit msg`)                            │
│  > ...                                                                 │
│                                                                        │
│  > ### 📢 Review Revisions & Follow-Up Notes (Revision R1)             │  <-- EARLIEST ROUND STACKED BELOW
│  > ...                                                                 │
│                                                                        │
│  ──────────────────────────────────────────────────────────────────    │
│  ## 🎯 Executive Overview & Architectural Context                      │  <-- CUMULATIVE CORE
│  ## 🚧 Target Branch & Dependencies                                    │
│  ## 📂 Detailed File-by-File Changes                                   │
│  ## 🔗 Verification Evidence & Test Execution Report                   │
│  ## ⚠️ Post-Merge Action Required                                       │
└────────────────────────────────────────────────────────────────────────┘
```

### Stacker Rules & Protocol:
1. **Zero Title Duplication Mandate:** **NEVER** include the PR title (e.g., `# <type>(<scope>): <headline>`) in the markdown body file or description. The title is passed exclusively via the `--title` CLI parameter during `gh pr create` / `gh pr edit`. Repeating it in the body creates redundant visual clutter in GitHub Enterprise.
2. **Revision Counting:** Detect existing `Revision R<N>` headers in the target PR doc. Increment to `Revision R<N+1>`.
3. **Top-Stacking Law:** Always prepend the new revision callout block **at the very top of the PR body** (above older revision blocks and above the horizontal divider `---`).
4. **Structured Review Block Schema:**
   Every revision block must contain:
   * **Latest Commit:** `<short-sha>` and `<commit-message>`.
   * **Review Verdict Addressed:** Concise summary of the review comments, mentor questions, or testing failures resolved.
   * **Numbered Itemized Changes:**
     * **Defect / Comment:** The exact issue flagged during review.
     * **Fix / Resolution:** The surgical code modification and technical rationale.
     * **PR Cross-Alignment:** If touching shared framework files (e.g. `Jenkinsfile:151`, shared utilities), explicitly document alignment with sibling PRs to guarantee zero merge conflicts upon merge.
   * **Verification & Rerun Parameters:** Exact job name, test suite, and parameter overrides needed to re-verify the fix.
5. **Cumulative Refresh:** Update the cumulative 5-section body below so that file diffs and verification evidence reflect the latest state without losing historical context.

---

## Phase 5: Output & Storage in docs/ (Markdown First Mandate)

**MANDATE:** Always persist the complete Pull Request markdown document to disk **BEFORE** asking for the green light to dispatch.

1. **Local Markdown File Storage:**
   Write or update the permanent markdown record following project convention:
   * **Pattern A (Dedicated PR Folder):** `docs/PRs/ORCH/PR_ORCHESTRATOR_<FEATURE>.md` or `docs/PRs/ASSERT/PR_ASSERTION_ENGINE_<FEATURE>.md`
   * **Pattern B (Test Case Folder):** `docs/TCs/<FeatureName>/PR_<REPO>_<FEATURE>.md`
   * **Pattern C (Standard Docs):** `docs/PRs/PR_<REPO>_<FEATURE>.md`
   * *Mandate:* Do **NOT** include the PR title as an `H1` at the top of the markdown file. Begin directly with the Revision Stacker block (if present) or `## 🎯 Executive Overview & Architectural Context`. The title is supplied separately via `--title` to prevent duplication on GitHub Enterprise.
2. **Terminal Presentation:**
   * Output the complete, copy-pasteable Markdown document inside monospace code fencing in the chat response.
3. **Dispatch Preview:**
   * Emit direct, clickable GitHub compare URLs:
     `https://<server>/<org>/<repo>/compare/<target_branch>...<source_branch>?expand=1`
   * Display the target repository, source branch, and target base branch.

---

## Phase 6: Interactive Green-Light Gate & Autonomous Dispatch

Once the Markdown document is created on disk and presented in chat, trigger the programmatic creation gate.

### 1. The Green-Light Gate Protocol (`ask_user`)
The agent **MUST NEVER** execute `git push` or dispatch a PR without explicit user confirmation. Always prompt via `ask_user`:

```yaml
header: "PR Dispatch"
type: "yesno"
question: "Pull Request document generated at '<path/to/docs/PRs/PR_xxx.md>'. Ready to push '<branch>' and dispatch this PR to '<target_branch>' on GitHub Enterprise?"
```

### 2. Autonomous Execution on Green Light ("Yes")
When the user confirms "Yes", execute the following sequence:

1. **CLI Resolution:**
   * Check if `gh` is in PATH. If not, fallback to `"C:\Program Files\GitHub CLI\gh.exe"`.
2. **Push Feature Branch:**
   ```powershell
   git push -u origin <current_branch>
   ```
3. **Dispatch Pull Request to GitHub Enterprise:**
   * **Mode A (Fresh PR Creation):**
     ```powershell
     gh pr create --repo <org>/<repo> --base <target_branch> --head <current_branch> --title "<conventional_title>" --body-file "<path/to/docs/PRs/PR_xxx.md>"
     ```
   * **Mode B (Revision Stacker Update on Existing PR):**
     ```powershell
     gh pr edit <pr_number> --body-file "<path/to/docs/PRs/PR_xxx.md>"
     ```
4. **Capture Telemetry & Live URL:**
   * Parse the resulting live GitHub PR URL from stdout (e.g. `https://github.com/<org>/<repo>/pull/<id>`).
5. **Context Bank Synchronization:**
   * Update the active project card in `docs/tasks/open/TASK-XXX_*.md`:
     * Update frontmatter `status:` to `READY_FOR_PR` or `READY_TO_MERGE`.
     * Append the live PR link under `## 🔗 Verification & Artifacts`.
   * Update the status column in `docs/tasks/README.md`.
6. **User Output:**
   * Report the live PR URL with direct hyperlink and status confirmation.

### 3. Handling User Adjustments ("No")
If the user answers "No":
* Halt execution immediately without pushing branches or contacting GitHub.
* Ask what adjustments are needed (e.g., diff tuning, title refinement, or extra checklist items).
