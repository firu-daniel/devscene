### 90. Review gates row: the given round beside a newer review file

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_row.py` — `test_the_given_round_is_worked_on_beside_a_newer_review_file`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `Right contains one more item: 'review_1_round_2'`, because the second gate round never ran.

**Log:** `tests/test_terminal_review_gates_row.py:737: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the row stops before gate round 2.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
