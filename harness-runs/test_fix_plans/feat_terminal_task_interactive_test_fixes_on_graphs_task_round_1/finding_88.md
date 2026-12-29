### 88. Review gates row: a function's failure asked and answered

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_row.py` — `test_a_functions_failure_is_asked_answered_and_gone_on_from`, cases `[_at_commit-commit-handed_off]` and `[_at_fix_push-fix_push-handed_off]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round parks at `pick` instead of handing the next agent out.

**Log:** `tests/test_terminal_review_gates_row.py:670`, then `:309: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`).

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
