### 80. Review gates interruptions: a pause while a plan agent is out

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py` — `test_a_pause_placed_while_an_agent_of_the_plan_is_out_commits_nothing`, cases `[write-typed-again]`, `[check-0-typed-again]`, `[revise-0-typed-again]` and `[check-1-typed-again]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round asks at `pick` instead of going on.

**Log:** `tests/test_terminal_review_gates_interruptions.py:1084`, `in _goes_on_once_stopped`, `:496: in _goes_on`, then `:376: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`).

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
