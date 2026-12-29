### 9. Task planning: a kill at a fix waits for its gate round

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_task_planning_run.py` — `test_a_kill_at_a_fix_waits_for_its_own_gate_round`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: no call was killed: Action(kind='ask', …)`.

**Log:** `tests/test_task_planning_run.py:825`, then `tests/terminal_docs_run.py:227: AssertionError`; the notes end `Item 1 committed: …`, `PARKED: feat_x — 1 question(s)`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` and never reaches the later round's fix the kill is planted at.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix (`65207b21`, Test fix 3), established by the single-file run

- **(a)** Named test `test_a_kill_at_a_fix_waits_for_its_own_gate_round`; file run: `devscene-flow-host/tests/test_task_planning_run.py`.
- **(b)** `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_task_planning_run.py` → `145 passed in 82.70s`, no failure or skip, so the named test passed. `_before_pick` already reads `if not (root / self._index).exists() and committed_bytes(root, self._index) is not None:`.
- **(c)** No code file was edited.
