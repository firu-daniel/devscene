### 74. Review gates interruptions: a round killed at a commit

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py` — `test_a_round_killed_at_a_commit_is_taken_up`, 12 cases: `[<point>-session-typed-again]` and `[<point>-headless-typed-again]` for `plan-before`, `plan-landed`, `fix-before` and `fix-ticked`; `[<point>-session-typed-again]` and `[<point>-session-headless-next]` for `RG-ticked` and `RG-landed`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round asks at `pick` instead of going on; the `RG` cases fail in `tests/terminal_docs_run.py`, the no-call-was-killed check.

**Log:** `tests/test_terminal_review_gates_interruptions.py:833`, `:496: in _goes_on`, then `:376: AssertionError`; the `RG` cases `:832`, then `tests/terminal_docs_run.py:227: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round never reaches the tick of `RG`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
