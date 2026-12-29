### 78. Review gates interruptions: a stop while a round runs

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py` — `test_a_stop_placed_while_a_round_runs_asks_its_processes_to_end`, 6 cases: `[<when>-STOP-stop-typed-again]`, `[<when>-AUTONOMOUS_STOP-kill-switch-typed-again]` and `[<when>-PAUSE-pause-typed-again]` for `inside-a-call` and `between-two-calls`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round asks at `pick` instead of going on.

**Log:** `tests/test_terminal_review_gates_interruptions.py:1022`, `:496: in _goes_on`, then `:376: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`).

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
