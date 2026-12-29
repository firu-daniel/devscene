### 109. Review gates, user's changes: an edited input

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py` — `test_an_edited_input_is_screened_and_committed_alone`, 30 cases: `[<when>-<input>-run-copy]` and `[<when>-<input>-main-checkout]` for `round`, `writer`, `implementer`, `reviewer` and `last-reviewer`, each with `this-review`, `earlier-review` and `task-prompt`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: Action(kind='ask', …)`; the `last-reviewer` cases read `assert ('ask', None) == ('done', None)`.

**Log:** `tests/test_terminal_review_gates_users_changes.py:1495`, then `:443: AssertionError`; the `last-reviewer` cases `:1497: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the round asks at `pick`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
