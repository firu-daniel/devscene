### 84. Review gates interruptions: a refused commit

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py` — `test_a_refused_commit_is_made_once_answered`, cases `[plan-typed-again]`, `[fix-typed-again]`, `[RG-typed-again]` and `[RG-headless-next]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round asks at `pick` instead of going on; the `RG` cases fail in `_asked_at_a_commit`, whose question is not about the planted refusal.

**Log:** `tests/test_terminal_review_gates_interruptions.py:1360`, `:496: in _goes_on`, then `:376: AssertionError`; the `RG` cases `:1355`, `:1344: in _asked_at_a_commit`, then `:1136: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round never reaches the commit of `RG`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
