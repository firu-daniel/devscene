### 122. Round starts: a newer round a headless run starts

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_round_starts.py` — `test_a_newer_round_a_headless_run_starts_has_its_own_statistics_and_observations`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: the session ended before its cut`.

**Log:** `tests/test_terminal_round_starts.py:2030`, `:377: in _type`, then `tests/terminal_docs_run.py:205: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the session most likely ended at that question, before the step the test cuts it at. This log entry does not print the question.

**Suspected shared cause:** likely the same cause as Finding 3 — the session ends before the steps that follow the gates.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that and the test passes, nothing is left to change. Do not edit the test.
