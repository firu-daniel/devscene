### 7. Round planning: a kill at the tick of `RG`

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_round_planning_run.py` — `test_a_kill_at_the_tick_of_rg`, cases `[ticked-session]` and `[landed-session]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: no call was killed: Action(kind='ask', …)`.

**Log:** `tests/test_round_planning_run.py:462`, `:414: in _drive_until_killed`, then `tests/terminal_docs_run.py:227: AssertionError`; the notes end `Item 2 committed: …`, `PARKED: feat_x — 1 question(s)`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` and never reaches the tick the kill is planted at.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix, established by the single-file run of `tests/test_round_planning_run.py`

- **(a)** Named test: `test_a_kill_at_the_tick_of_rg`, cases `[ticked-session]` and `[landed-session]`, in `devscene-flow-host/tests/test_round_planning_run.py`. Fix site also read: `GuardedLoopFunctions._before_pick` refuses a missing index only when `committed_bytes(root, self._index) is not None`.
- **(b)** Command: `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_round_planning_run.py`. Result: `158 passed`, no failure or skip in the file, so both named cases passed.
- **(c)** No code file was edited.
