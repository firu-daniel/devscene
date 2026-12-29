### 116. Round observations: the entries of every part

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_round_observations.py` — `test_a_round_has_the_entries_of_every_part_and_the_sessions_note`, cases `[1]` and `[5]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then case `[1]` fails with `assert ('ask', None) == ('done', None)` and case `[5]` with `AssertionError: the session ended before its cut`.

**Log:** `tests/test_terminal_round_observations.py:2034`, `:461: in _typed`, then `:450: AssertionError`; case `[5]` `:2049`, `:472: in _cut_at`, then `tests/terminal_docs_run.py:205: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick` and never reaches the later cut.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
