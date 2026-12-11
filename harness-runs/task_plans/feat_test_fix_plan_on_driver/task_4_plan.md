### Task 4 — The round's test-fix paths and its logs as records: findings folder, review folder, log, earlier logs

**Goal:** Give the flow host each path G.2 and G.3 name, read off the core's `## Setup` step 2 table and G.0's log shape, so no later task composes one by hand.

**Where this layer stops.** `records` only: path functions and an existence check. They decide nothing about the round. Task 6 renders these paths into prompts, Task 8 commits with them, and Task 11 holds each to its core row. Keep every module docstring's *"The rule:"* and *"Deliberately not covered"* current.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py`
- `devscene-flow-host/src/devscene_flow_host/records/gate_lane.py`
- `devscene-flow-host/tests/test_test_fix_plans.py`
- `devscene-flow-host/tests/test_gate_lane.py`

**Work:**

- [ ] **`records/test_fix_plans.py`.** Add these beside `test_fix_plan_path(state_dir, branch, gate_key, j)`, each returning a repo-relative POSIX string:
  - `test_fix_findings_dir(state_dir, branch, gate_key, j) -> str` is the `<test_fix_findings_dir>` row, `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>/`, with its trailing `/`.
  - `test_fix_review_folder(state_dir, branch, gate_key, j) -> str` is the `<test_fix_review_folder>` row, `<state_dir>/test_fix_plan_reviews/<branch>_<gate_key>_round_<j>/`.
  - Put the new directory name in a `Final`, `TEST_FIX_PLAN_REVIEWS_DIRECTORY = "test_fix_plan_reviews"`. Extend the docstring's rule to name both rows.
- [ ] **`records/gate_lane.py`.**
  - Add `gate_log_path(state_dir, branch, label) -> str`. It is the repo-relative `<state_dir>/test_run_logs/<sanitized branch>/<label>.log` G.0's answer arm binds, the branch sanitized by one private `_sanitized_branch(branch)` in `records/gate_lane.py`, factored out of `gate_lane_dir` so both functions call it and the lane's path rule has one body. The suffix goes inline, as `ledger_path` writes `_progress.md`.
  - Add `earlier_gate_logs(repo_root, state_dir, branch, gate_key, j) -> tuple[str, ...]`, which is G.2's `Earlier logs:`: `gate_log_path(…, gate_label(gate_key, i))` for each `i` from 1 to `j - 1`, ascending, kept only where `repo_root / <path>` is a file.
  - Name `run-test-suite.sh`'s `THE LOG IS VERSIONED PER ROUND` in the docstring.
- [ ] **`tests/test_test_fix_plans.py`.** One case per new function asserting the literal path for `state_dir="state"`, branch `feat_x`, key `task`, round `2`. A branch carrying `/` is kept as given here: only the lane sanitizes.
- [ ] **`tests/test_gate_lane.py`.**
  - `gate_log_path` for a branch `feat/x` yields `state/test_run_logs/feat-x/task_round_3.log`.
  - `earlier_gate_logs` for `j=3`, with round 1's log planted under `tmp_path` and round 2's absent, is `(<round 1's path>,)`.
  - `j=1` yields `()`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_test_fix_plans.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_lane.py` passes.
- Every expected path is a literal written from the core's `## Setup` step 2 table and G.0's log sentence, never from the function's output.

**Deviations from plan:**

- **Assumption:** `_sanitized_branch(branch)` only replaces `/` with `-`; the empty-branch `RecordError` stays in `gate_lane_dir`, so `gate_log_path` and `earlier_gate_logs` do not refuse an empty branch (listed under `gate_lane.py`'s *"Deliberately not covered"*). It is reversible: moving the check into `_sanitized_branch` changes no caller that passes a branch.
- In `tests/test_test_fix_plans.py`, the two new functions are imported under aliases (`fix_findings_dir`, `fix_review_folder`), the same way `test_fix_plan_path` already was, so pytest does not collect them as tests. One extra case checks that a branch carrying `/` is kept as given, as the plan's bullet asks.
