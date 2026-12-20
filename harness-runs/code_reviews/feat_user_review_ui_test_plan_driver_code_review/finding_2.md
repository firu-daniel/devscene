### 2. `UI_TEST_PLAN_PHASE` names two different constants in the `host` layer

**File:** `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_step.py` → `UI_TEST_PLAN_PHASE: Final = "QA"`

**Problem.** The branch adds two module-level constants with the same name in the same layer:

- `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `UI_TEST_PLAN_PHASE: Final = Phase(UI_TEST_PLAN_FLOW, (UI_TEST_PLAN_ENTRY,), "[uitests-drive] ")`. This is the engine table's row. `engine_run.py` imports it, and `devscene-flow-host/README.md` and `docs/flow-graph-walker.md` cite it by this name.
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_step.py` → `UI_TEST_PLAN_PHASE: Final = "QA"`. This is the leading word of the step's narration lines (`NOTHING_LINE`, and the `phase=` argument to `log_landed`, `report_push` and `tick_entry`).

A citation of `UI_TEST_PLAN_PHASE` is therefore ambiguous between the row and a narration prefix. Only `ui_test_plan_step.py` uses the second constant: no other module and no test imports it.

**Fix.** In `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_step.py` only, rename `UI_TEST_PLAN_PHASE` to `NARRATION_PHASE`. That means its definition (`NARRATION_PHASE: Final = "QA"`), its use inside `NOTHING_LINE`'s f-string, and the three `phase=UI_TEST_PLAN_PHASE` arguments in `_commit_plan` and `_tick`. Leave `host/phases.py` → `UI_TEST_PLAN_PHASE` and every citation of it unchanged. The fix edits no test file, so the only runs it needs are the configured typecheck command, `bash scripts/typecheck.sh` (`devscene.config.json` → `commands.typecheck`), and the tree guards its change selects.
