### 6. Round planning: the gates' commits leave the user's files out

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_round_planning_run.py` — `test_the_commits_of_the_gates_leave_the_users_files_out`, cases `[run-copy]` and `[main-checkout]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('stopped', 'stop')`.

**Log:** `tests/test_round_planning_run.py:287`, then `:221: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix (65207b21, Test fix 3), established by the single-file run of tests/test_round_planning_run.py

- **(a)** Named test: `test_the_commits_of_the_gates_leave_the_users_files_out`, cases `[run-copy]` and `[main-checkout]`; file run: `devscene-flow-host/tests/test_round_planning_run.py`.
- **(b)** Command: `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_round_planning_run.py`. Result: `158 passed`, no failure and no skip, so both named cases passed. `_before_pick` already refuses a missing index only when `committed_bytes(root, self._index) is not None`.
- **(c)** No code file was edited.
