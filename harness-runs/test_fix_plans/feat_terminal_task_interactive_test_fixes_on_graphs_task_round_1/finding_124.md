### 124. Task run: a failed round's agents and the next round

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_task_run.py` — `test_a_failed_rounds_agents_go_out_one_by_one_and_the_next_round_passes`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert 'action: ask' == 'action: dispatch'`.

**Log:** `tests/test_terminal_task_run.py:1846`, then `:1033: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
