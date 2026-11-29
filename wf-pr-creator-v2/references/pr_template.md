# Standard Pull Request & Revision Thread Template

Use this canonical layout when formatting initial Pull Requests or appending chronological review revisions.
*(Do NOT include the PR title as an H1 here; it is supplied exclusively via the GitHub `--title` field to avoid repetition).*

```markdown
<!-- ========================================================================= -->
<!-- CANONICAL PR CORE (Initial PR Body — Left Intact on GitHub)                -->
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

| File Path | Architectural Role & Summary of Changes |
| :--- | :--- |
| `path/to/core_file.py` | Added `<method_name>` to handle `<responsibility>`; prevents `<issue>`. |
| `path/to/test_suite.py` | Implemented test coverage for `<condition>` validating `<state>`. |
| `path/to/config.json` | Updated `<parameter>` threshold to `<value>`. |

<details>
<summary>🔍 <b>Deep Dive Code Rationales & Method Level Explanations</b> (Click to Expand)</summary>

### 1. `path/to/core_file.py`
- **What Changed:** Added `validate_tokens()` check before initiating connection loop.
- **Why:** Prevents socket deadlock when incoming auth tokens expire mid-session.
- **Key Code Snippet:**
  ```python
  if token.is_expired():
      refresh_auth_session()
  ```

### 2. `path/to/test_suite.py`
- **What Changed:** Added automated negative assertion for timeout edge case.
- **Why:** Verifies error code 408 is gracefully handled without uncaught exceptions.

</details>

---

## 🔗 Verification Evidence & Test Execution Report
- **Local Test Execution:** `pytest` / `mvn test` pass rate: **`X / X passed (100%)`**.
- **Automated CI Build:** [Job Name / Execution #NN](https://<ci-server>/job/<job_name>/<build_id>/)
- **Live Verification Log / Artifact:**
  ```text
  [PASS] TestScenario_01_AuthTraversal: Expected 200, Received 200 (Duration: 1.2s)
  [PASS] TestScenario_02_TimeoutRecovery: Handled gracefully (Duration: 0.8s)
  ```

---

## ⚠️ Post-Merge Action Required
- [ ] Notify deployment orchestrator for downstream dependency trigger.
- [ ] *(Or explicitly state: "None. Zero downstream migration or runtime intervention required.")*

<!-- ========================================================================= -->
<!-- REVISION THREAD COMMENTS (Chronological Order at Bottom)                  -->
<!-- When review feedback is addressed, append a new block below and dispatch  -->
<!-- as a comment to the PR discussion thread via 'gh pr comment <pr_number>'. -->
<!-- ========================================================================= -->

---

## 📢 Review Revision Notes (Revision R1 — YYYY-MM-DD)
**Latest Commit:** `<commit_sha>` (`<commit_message>`)  
**Review Feedback Addressed:** Summary of code review comments resolved in this round.

1. **<Component / Fix Title> (`<path/to/file>` Line <NN>):**
   - **Defect / Comment:** What was flagged by the reviewer.
   - **Fix / Resolution:** Concrete architectural fix and technical justification.
   - **PR Cross-Alignment:** (If applicable) Alignment across sibling PRs.
2. **Verification & Rerun Parameters:**
   - Exact test runner command, parameters, or CI build link.

---

## 📢 Review Revision Notes (Revision R2 — YYYY-MM-DD)
**Latest Commit:** `<commit_sha>` (`<commit_message>`)  
**Review Feedback Addressed:** Second round review comments addressed...
```
