### 92. Review gates, user's changes: during the interactive tests

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py` — `test_changes_made_during_the_interactive_tests_stay_as_the_user_has_them`, cases `[run-copy]` and `[main-checkout]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('stopped', 'stop')`.

**Log:** `tests/test_terminal_review_gates_users_changes.py:538`, then `:443: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
