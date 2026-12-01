### 3. `UI_TEST_SLOT` is still defined in `planning_functions.py`, which no longer reads it; its only reader is `run_exits.py`

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` (module level) — `UI_TEST_SLOT: Final = "ui_test"`

`UI_TEST_SLOT` belonged to the retired `PlanningHooks`. Its `_ui_test_plan_written` read the `End`'s `ui_test` report through it. Task 8 moved the constant into `planning_functions.py`, but `PlanningFunctions._ui_test_plan_written` now decides from the ledger and the index on disk alone, so nothing in that module uses the constant. Its only reader is `host/run_exits.py` → `_ui_status`, which imports it from `planning_functions`.

`.claude/context/devscene-flow-host.md` → `## Shared code and constants` says a fixed literal is a `Final` constant "in the module that reads or writes them, and another module imports them from there". As things stand, the module that defines the constant does not read it, and the module that reads it imports it from elsewhere. Moving the constant changes no behaviour.

**Fix:**

1. In `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`, delete the line `UI_TEST_SLOT: Final = "ui_test"`. Keep `UI_TEST_INDEX_PATH: Final = "ui_test_index"`.
2. In `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`, remove `UI_TEST_SLOT,` from the `from devscene_flow_host.host.planning_functions import (` list, leaving `UI_TEST_INDEX_PATH` and `commit_round`.
3. In the same file, add `UI_TEST_SLOT: Final = "ui_test"` to the block of `UI_*` constants, directly above `UI_PASSED: Final = "passed"`.

No test file imports `UI_TEST_SLOT` and no test file changes, so this fix runs no test.
