### 12. Task gates agreement: an unusable return

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_agreement.py` — `test_an_unusable_return_is_tried_again`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `AssertionError: Action(kind='ask', …)`.

**Log:** `tests/test_terminal_gates_agreement.py:471`, then `:327: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix, established by the single-file run of `tests/test_terminal_gates_agreement.py`

- **(a)** Named test `test_an_unusable_return_is_tried_again`; file run: `devscene-flow-host/tests/test_terminal_gates_agreement.py`.
- **(b)** `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_terminal_gates_agreement.py` ended `21 passed`, with no failure or skip, so the named test passed. `GuardedLoopFunctions._before_pick` already reads `if not (root / self._index).exists() and committed_bytes(root, self._index) is not None:`, from commit `65207b21` (Test fix 3).
- **(c)** No code file was edited.
