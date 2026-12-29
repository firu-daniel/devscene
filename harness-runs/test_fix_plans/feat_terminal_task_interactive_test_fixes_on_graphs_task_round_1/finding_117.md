### 117. Round observations: a round taken over from a killed drive

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_round_observations.py` — `test_a_round_a_session_took_over_from_a_killed_drive_has_every_entry_once`, case `[gates]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: Action(kind='ask', …)`.

**Log:** `tests/test_terminal_round_observations.py:2276`, then `:450: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
