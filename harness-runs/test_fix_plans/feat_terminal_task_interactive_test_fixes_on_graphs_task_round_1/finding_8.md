### 8. Task planning: a failed round passes on both routes

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_task_planning_run.py` — `test_a_failed_round_is_planned_fixed_and_passed_on_both_routes`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('done', None)`.

**Log:** `tests/test_task_planning_run.py:528: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix, established by the single-file run of `tests/test_task_planning_run.py`

- **(a)** Named test `test_a_failed_round_is_planned_fixed_and_passed_on_both_routes`, in `devscene-flow-host/tests/test_task_planning_run.py`.
- **(b)** Ran `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_task_planning_run.py`: `145 passed`, no failure or skip, the named test among them. The fix site already carries the fix, from commit `65207b21` (Test fix 3): `_before_pick` refuses only on `not (root / self._index).exists() and committed_bytes(root, self._index) is not None`.
- **(c)** No code file was edited.
