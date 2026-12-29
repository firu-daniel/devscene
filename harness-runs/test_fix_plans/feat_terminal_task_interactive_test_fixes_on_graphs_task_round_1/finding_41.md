### 41. Task gates, user's changes: in the plan's own files

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_users_changes.py` — `test_a_change_in_the_plans_own_files_is_asked_about_while_it_stands`, 14 cases: `[<change>-run-copy]` and `[<change>-main-checkout]` for `index-moved`, `finding-committed`, `finding-moved`, `review-file-in-a-round-committed`, `review-file-in-a-round-moved`, `index-at-a-question-committed` and `index-at-a-question-moved`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('done', None)`.

**Log:** `tests/test_terminal_gates_users_changes.py:552`, then `:275: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
