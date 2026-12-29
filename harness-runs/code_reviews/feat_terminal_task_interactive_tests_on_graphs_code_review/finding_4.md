### 4. `TestRound.has_plan` has no reader

**File:** `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py` (`TestRound`) — "has_plan: bool"

No module under `devscene-flow-host/src` or `devscene-run-report/src` reads `has_plan`. `resolve_test_round` decides by `open_tests` alone, which is empty both without a plan and with every test ticked. Only two test files name the field, to build or compare the value.

**Fix:**

- Remove the `has_plan` field from `TestRound`.
- In `read_test_round`, remove the local `has_plan` and the `has_plan=` argument, and pass `open_tests=_open_tests(plan) if plan.is_file() else ()`.
- Remove the `has_plan=` arguments in `devscene-flow-host/tests/test_ui_test_rounds.py` and `devscene-flow-host/tests/test_test_results.py`.
