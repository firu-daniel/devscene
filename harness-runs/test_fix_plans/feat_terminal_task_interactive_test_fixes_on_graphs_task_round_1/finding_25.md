### 25. Task gates interruptions: a run killed at a commit

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_interruptions.py` — `test_a_run_killed_at_a_commit_is_taken_up`, 12 cases: `[<point>-session-typed-again]` and `[<point>-headless-typed-again]` for `plan-before`, `plan-landed`, `fix-before` and `fix-ticked`; `[<point>-session-typed-again]` and `[<point>-session-headless-next]` for `G-ticked` and `G-landed`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: Action(kind='ask', …)` in the `plan` and `fix` cases and with `AssertionError` in `tests/terminal_docs_run.py:227`, the no-call-was-killed check, in the `G` cases.

**Log:** `tests/test_terminal_gates_interruptions.py:625`, `:400: in _goes_on`, then `:303: AssertionError`; the `G` cases `:624`, `:600: in plant_and_kill`, then `tests/terminal_docs_run.py:227: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on, and never reaches the tick of `G`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
