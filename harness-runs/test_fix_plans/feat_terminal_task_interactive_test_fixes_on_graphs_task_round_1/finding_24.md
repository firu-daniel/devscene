### 24. Task gates interruptions: a headless drive killed at an agent

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_interruptions.py` — `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session`, 12 cases: `[<agent>-out]` and `[<agent>-wrote]` for `write`, `check-0`, `revise-0`, `check-1`, `fix-app` and `fix-general`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('done', None)`.

**Log:** `tests/test_terminal_gates_interruptions.py:553`, `:400: in _goes_on`, then `:303: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
