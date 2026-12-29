### 120. Round starts: a second round's gates hold nothing earlier

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_round_starts.py` — `test_a_second_rounds_gates_hold_nothing_of_the_task_runs_or_of_the_first_rounds`, cases `[headless]` and `[typed]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('stopped', 'stop')`.

**Log:** `tests/test_terminal_round_starts.py:1418`, then `:381: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
