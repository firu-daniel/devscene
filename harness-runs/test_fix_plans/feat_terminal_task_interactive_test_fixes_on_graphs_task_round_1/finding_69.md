### 69. Review gates agreement: one session from review file to passed gates

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`.

**Failing test:** `devscene-flow-host/tests/test_terminal_review_gates_agreement.py` — `test_one_session_goes_from_the_review_file_to_the_passed_gates`, cases `[tests off-round 1]`, `[tests off-round 2]`, `[tests on-round 1]` and `[tests on-round 2]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs this test, then it fails with an `AssertionError`, because the round asks at `pick` instead of going on.

**Log:** `tests/test_terminal_review_gates_agreement.py:1227`, then `:429: AssertionError`.

**Diagnosis:** New this round. Once a gate round's last fix lands, `pick` is guarded by the next round's index, which does not exist yet. `_before_pick` refuses any index missing from disk (`INDEX_GONE_CAUSE`, commit `3cc2ca71`).

**Suspected shared cause:** likely the same cause as Finding 3 — the same refusal at `pick`.

**Fix:** In `_before_pick`, refuse a missing index only when `HEAD` holds it (`committed_bytes(root, self._index) is not None`). Where the tree already does that, nothing is left to change. Do not edit the test.
