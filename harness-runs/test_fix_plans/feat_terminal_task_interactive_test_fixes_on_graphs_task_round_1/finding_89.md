### 89. Review gates row: earlier answers stay out of round 2

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_row.py` — `test_an_answer_of_the_task_run_or_of_round_1_is_in_no_prompt_of_round_2`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert 'park' == 'handed_off'`.

**Log:** `tests/test_terminal_review_gates_row.py:716`, then `:309: AssertionError`; the park's question says answering re-runs `pick`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`).

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
