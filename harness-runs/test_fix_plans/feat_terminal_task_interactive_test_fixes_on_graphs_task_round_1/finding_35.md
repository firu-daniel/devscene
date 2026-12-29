### 35. Task gates interruptions: a held push

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_interruptions.py` — `test_a_held_push_is_asked_about_until_it_goes_through`, cases `[plan-typed-again]`, `[fix-typed-again]`, `[G-typed-again]` and `[G-headless-next]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then the `plan` and `fix` cases fail with `assert ('ask', None) == ('done', None)` and the `G` cases with `assert '.github/workflows/ci.yml' in '# A call failed at pick (pick_entry)…'`.

**Log:** `tests/test_terminal_gates_interruptions.py:1124`, `:400: in _goes_on`, then `:303: AssertionError`; the `G` cases `:1117`, `:1078: in _asked_at_a_commit`, then `:895: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on to the push of `G`.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
