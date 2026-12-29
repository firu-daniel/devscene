### 95. Review gates, user's changes: when a verdict is kept

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py` — `test_a_verdict_is_kept_while_no_file_outside_the_state_directory_changed`, 14 cases: `[<change>-run-copy]` and `[<change>-main-checkout]` for `nothing`, `a-file-of-the-state-directory`, `a-committed-file`, `a-file-already-uncommitted`, `a-new-file`, `a-file-of-the-state-directory-in-a-round` and `a-committed-file-in-a-round`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: Action(kind='ask', …)`.

**Log:** `tests/test_terminal_review_gates_users_changes.py:628`, then `:443: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
