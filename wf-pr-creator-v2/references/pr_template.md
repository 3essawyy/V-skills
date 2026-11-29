# Standard Pull Request Template (With Revision Stacker Support)

Use this canonical layout when formatting initial Pull Requests or stacking iterative review revisions.
*(Do NOT include the PR title as an H1 here; it is supplied exclusively via the GitHub `--title` field to avoid repetition).*

```markdown
<!-- ========================================================================= -->
<!-- REVISION STACKER ZONE (Newest Revision on Top)                             -->
<!-- When submitting follow-up review fixes, prepend a new block here.          -->
<!-- ========================================================================= -->

> ### 📢 Review Revisions & Follow-Up Notes (Revision R2 — YYYY-MM-DD)
> **Latest Commit:** `<commit_sha>` (`<commit_message>`)  
> **Review Verdict Addressed:** Summary of mentor / senior code review comments resolved in this round.
>
> 1. **<Component / Fix Title> (`<path/to/file>` Line <NN>):**
>    - **Defect / Comment:** What was flagged by the reviewer or identified during verification.
>    - **Fix / Resolution:** Concrete architectural fix and technical justification.
>    - **PR Cross-Alignment:** (If applicable) Alignment across sibling PRs touching shared files to guarantee zero merge conflicts.
> 2. **<Component 2>:**
>    - **Defect:** ...
>    - **Fix:** ...
> 3. **Verification & Rerun Parameters:**
>    - Parameters to replicate green verification (e.g., `SUITE_NAME`, `Branch`, `Node`, Jenkins job URL).

> ### 📢 Review Revisions & Follow-Up Notes (Revision R1 — YYYY-MM-DD)
> **Latest Commit:** `<previous_sha>` (`<previous_message>`)  
> **Review Verdict Addressed:** Initial round of review comments addressed...

---

<!-- ========================================================================= -->
<!-- CUMULATIVE CANONICAL PR CORE (Reflects Total State of the Feature)         -->
<!-- ========================================================================= -->

## 🎯 Executive Overview & Architectural Context
A clear, high-signal narrative explaining:
- **Problem Statement:** What issue, limitation, or requirement prompted this change?
- **Architectural Solution:** How does this implementation address the problem at the system level?
- **Workflow Impact:** How does this change behave at runtime across relevant environments/tiers?

---

## 🚧 Target Branch & Dependencies
- **Target Base Branch:** `<target_branch>` (e.g., `dev`, `develop`, `master`, or feature branch)
- **Branch Dependencies & Pre-Requisites:**
  - [ ] Sibling PR / Upstream Branch: `<PR_URL_OR_BRANCH>` (must be merged prior to this PR)
  - [ ] External Service / DB Migration: `<Details>`
  - *(If none, explicitly state: "None. Standalone branch targeting `<target_branch>`.")*

---

## 📂 Detailed File-by-File Changes

### 1. `path/to/file1.ext` (<New File | Modified | Deleted>)
* **What Changed:**
  - Bulleted summary of specific functions, classes, configuration keys, or regexes changed.
* **Why:**
  - Architectural rationale, bug explanation, or interface compliance justifying the edit.

```<language>
// Highlight critical diff snippet or new implementation pattern
```

### 2. `path/to/file2.ext` (<New File | Modified | Deleted>)
* **What Changed:**
  - Bulleted summary of changes.
* **Why:**
  - Rationale for the change.

---

## 🔗 Verification Evidence & Test Execution Report
Concrete, verifiable proof that the code works as expected:
* **Automated Test Results:** Command executed and pass/fail summary (e.g., `pytest`, `mvn test`, `npm test`).
* **CI/CD Pipeline Evidence:** Direct hyperlink or build ID to passing CI/CD orchestrator run:
  👉 [View CI Build Report](<URL>)
* **Log Snippets / Terminal Proof:** Console excerpt demonstrating green exit status or expected behavior.

---

## ⚠️ Post-Merge Action Required
Explicit operational or configuration tasks required immediately after merge:
* **Configuration Repointing:** Batch scripts, environment variables, or config branches that must be repointed back to default branches (e.g., `dev` or `main`).
* **Feature Flags / Secrets:** Any environment variables or tokens that must be activated on deployment.
* **Downstream Dependencies:** Other repositories, PRs, or microservices that need to be triggered or synced.
* *(If no post-merge action is required, explicitly state: "None. Zero downstream migration or config repointing required.")*

---

## 🔀 GitHub Enterprise Compare URL
* [Compare `<target_branch>...<source_branch>` on GitHub Enterprise](https://<server>/<org>/<repo>/compare/<target_branch>...<source_branch>?expand=1)
```
