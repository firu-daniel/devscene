### 2. Import `KillSwitchSignals` from the module that defines it

**Site:** `devscene-flow-host/src/devscene_flow_host/host/row_walk.py` — `from devscene_flow_host.host.run_control import KillSwitchSignals as KillSwitchSignals`.

**Problem.** `.claude/context/devscene-flow-host.md` → `## The internal layers` states that each module *"imports the defining module of what it needs"*, and that tests import the same way. This branch moved `KillSwitchSignals` from `host/row_walk.py` to `host/run_control.py` and left a re-export behind, so the class now has two import paths. Only `host/planning_run.py` uses the defining one. These still go through `row_walk`:

- under `devscene-flow-host/src/devscene_flow_host/host/`: `single_row.py`, `run_gates_run.py`, `review_gates_run.py`, `review_gates_exits.py`, `ui_test_plan_run.py`, `ui_test_plan_exits.py`, `fix_plan_run.py`;
- under `devscene-flow-host/tests/`: `test_row_walk.py`, `test_review_gates_exits.py`, `test_ui_test_plan_exits.py`.

The import cycle recorded in `harness-runs/task_plans/feat_terminal_task_planning_on_graphs/task_5_plan.md` justifies the move, not the re-export: every importer above can reach `run_control`, which `row_walk` itself imports. The precedent that note names, `UI_TEST_FILES_TEMPLATE` in `host/run_exits.py`, is not a rule that licenses a second one.

`devscene-flow-host/README.md` was only half updated. Its layers table moved the class to `host/run_control.py`, while the `host` bullet of **The run driver.** still says `host/row_walk.py` shares *"the kill switch read as STOP"*.

**Fix.**

- [ ] In each source file and test file listed above, import `KillSwitchSignals` from `devscene_flow_host.host.run_control`, merged into the file's existing import of that module where it has one, and drop it from the `row_walk` import.
- [ ] In `host/row_walk.py`, which still uses the class in a signature, turn the re-export into a plain import merged with the `kill_switch_present` line.
- [ ] In `devscene-flow-host/tests/test_row_walk.py`, name `host/run_control.py` as the class's module in the header's rule. The cases may stay in this file.
- [ ] In `devscene-flow-host/README.md`, drop *"the kill switch read as STOP, "* from the sentence on what `host/row_walk.py` shares.

**Verification:** the configured typecheck passes, and each edited test file passes on its own through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`. No file imports `KillSwitchSignals` from `row_walk`.
