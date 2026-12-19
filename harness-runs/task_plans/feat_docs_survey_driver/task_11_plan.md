### Task 11 — Give the docs entry its row in the driver's phase table

**Goal:** Make the run driver walk the docs survey after the Run gates and before the branch statistics, and hand off at `Dd` when the row leaves it open.

**Depends on:** Task 10: `host/docs_survey_run.py` → `run_docs_survey_row(request: RowRequest) -> RowOutcome`, whose `next_entry` is `"Dd"` when the row left `Dd` open, else `None`. Task 9: `DOCS_SURVEY_FUNCTIONS` and `TICK_DOCS_SURVEY` in `host/docs_survey_step.py`. Task 1: the graph. Task 3: the prompt heading the agreement check reads.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (docstring only)
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`, `test_phases.py`, `test_engine_run.py`, `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`, and `observed_run.py` with the drive suites that assert its log lines (all under `devscene-flow-host/tests/`)

**Work:**

- [ ] `phases.py`: add `DOCS_SURVEY_PHASE: Final = Phase("task_docs_survey", (DOCS_ENTRY,), "[docs-drive] ")` between `RUN_GATES_PHASE` and `STATISTICS_PHASE` in `PHASE_TABLES["task"]`. The docstring's entries with no row become `E` alone.
- [ ] `engine_run.py`: add the row's runner to `_ROW_RUNNERS`, returning `_RowResult(outcome.kind, outcome.consumed, outcome.next_entry)`, and its `_resolved` arm, `_function_row_resolved(…, DOCS_ENTRY, call_is_open=True)`, because an empty survey's commit ticks `Dd` before the walk leaves the node. Update docstring steps 6 and 7: this row too may return a `next_entry`, and `Dd` is no longer an entry without a row.
- [ ] `run_driver.py`: name `[docs-drive] ` for the docs-survey row in the docstring's list of prefixes.
- [ ] `core_agreement.py`: add the flow to `CORE_FOR_FLOW` with `plugin/instructions/docs_phase_instructions.md`, to `_FUNCTION_TABLES`, and `TICK_DOCS_SURVEY: LANDED_WRONG_OUTCOME` to `_OWED_PARK`. In the docstring name the graph, its table, its tick, and `COMMIT_DOCS_TARGETS` among the commits that owe no park. In `test_core_agreement.py` load the graph in the real-graph mappings, renumber the `tables.task[<i>]` rows after it, and add the two cases each Phase D graph has: the real graph agrees, and a `landed_wrong` tick routed to a node is found.
- [ ] Update the suites that state the table. `test_phases.py`: the row order, the graph files, a case that the row owns `Dd`, and `E` alone left to the engine session. The `_RUN_FLOWS` tuples of the `test_run_driver_*.py` files: the new flow after `task_run_gates`. Full-table log assertions: one more `[run-drive] phase task_docs_survey: resolved` line for a `[-]` or `[x]` `Dd`. `test_engine_run.py`: new cases over a table holding the row, with its runner faked: `Dd` open and `next_entry="Dd"` hands off at once and runs no later row; `Dd` ticked by the row runs the statistics row in the same drive; `Dd` `[-]` never calls the runner; `E` open hands off at `E` first.

**Verification:**

- Each edited test file passes on its own, one plain call each, for example `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py`.
- With `Dd` `[-]`, a drive's commits, sessions and hand-off are what they were before this task, and its log gains only the `resolved` line.

**Deviations from plan:**

- `observed_run.py` and the drive suites over it are unchanged: it takes its flows from `host/phases.py` → `PHASE_TABLES`, its ledger already plants `Dd` `[-]`, and no suite over it asserts the full table's log lines.
- The second verification bullet was executed through `test_run_driver_command.py`, `test_run_driver_control.py` and `test_run_driver_walk.py`, whose only changed expectations are the flow list and the `resolved` line. The drive suites over `observed_run.py`, which this task did not edit, are deferred to the Run gates phase.
- `test_engine_run.py` has two cases beyond the plan's list: `Dd` `[x]` with a walk saved at `tick` runs the row, which holds `call_is_open=True`, and the runner is handed the request's fields.
