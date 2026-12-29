### 10. Task gates agreement: two findings and a pass in round 2

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_agreement.py` — `test_a_fail_two_findings_and_a_pass_in_round_2`, cases `[one call]` and `[three calls]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with `assert ('ask', None) == ('stopped', 'stop')`.

**Log:** `tests/test_terminal_gates_agreement.py:417`, then `:327: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`), so the run asks at `pick` instead of going on.

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.

## Already passing

**Cause:** already passing after an earlier fix (Test fix 3, 65207b21), established by the single-file run

- **(a)** Named test: `test_a_fail_two_findings_and_a_pass_in_round_2`, cases `[one call]` and `[three calls]`; file run: `devscene-flow-host/tests/test_terminal_gates_agreement.py`.
- **(b)** Command: `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_terminal_gates_agreement.py`. Result: `21 passed`, with no failure or skip, so both named cases passed. `_before_pick` already carries the fix: `if not (root / self._index).exists() and committed_bytes(root, self._index) is not None:`.
- **(c)** No code file was edited.
