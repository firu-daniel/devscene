### 4. Let the task gates go on after an answered finding is fixed

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_row.py` — `test_a_findings_answer_reaches_its_implementer_and_is_used_by_its_commit`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert 'park' == 'handed_off'`.

**Log:** `tests/test_terminal_gates_row.py:628`, then `:266: AssertionError`; the park reads `# G loop escalated at implement (blocker)` and the open question ``## Q1 — Re-run `pick`?``.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run parks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
