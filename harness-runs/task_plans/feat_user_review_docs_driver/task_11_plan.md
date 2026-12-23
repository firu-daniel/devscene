### Task 11 — Add the round's docs row to the user-review phase table

**Goal:** The run driver walks the round's docs graph between the round's Run gates and its branch statistics, and hands off at `R5d` only when the row leaves that entry open.

**Depends on:** Task 9, `host/review_docs_flow.py` → `REVIEW_DOCS_FLOW` and `host/review_docs_run.py` → `run_review_docs_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`, whose `handed_off` outcome carries `next_entry="R5d"` while that entry is open; Task 10, the flow's `CORE_FOR_FLOW` row, which check 15 needs.

**Where this task stops.** The working tree check still parks on a file an interrupted docs step left modified; Task 13 closes that. The round suites whose drives reach `R5d` are Task 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`, `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] `phases.py`: `REVIEW_DOCS_PHASE: Final = Phase(REVIEW_DOCS_FLOW, (REVIEW_DOCS_ENTRY,), "[rounddocs-drive] ")`, in `PHASE_TABLES[USER_REVIEW_ENGINE]` directly after `REVIEW_RUN_GATES_PHASE`. The docstring's ids with no row are then `E` and `R4`.
- [ ] `engine_run.py`: a runner `_run_review_docs_row` that passes `worked_in_this_drive=request.row_ran` and returns the outcome's `next_entry`; its `_ROW_RUNNERS` entry; and its `_resolved` branch, `_function_row_resolved` over `REVIEW_DOCS_ENTRY` with `call_is_open=True`.
- [ ] `engine_run.py` and `EngineRequest` docstrings: the round docs row in step 6's lists (the resolved check, the rows open on a saved `Call`, the rows told whether any row ran, the rows handed the request's fields, and the `handed_off` rows carrying a `next_entry`, which for this row is a list the engine session must continue or a docs phase found off).
- [ ] `test_engine_run.py`: a fake for the row as its neighbours have. With `R5d` open after the gates the row runs, and a fake that ticks it leads to the statistics, observations, digest and completion rows and `done` in one drive, each told whether a row ran before it; a fake handing off at `R5d` ends the drive there with no later row run; `R5d` ticked with a walk saved at `tick`, as a call and as a park, runs the row, and with none resolves it. The three cases that expect a hand-off at `R5d` before any row are restated to this, and the log lists gain `phase user_review_docs_survey: resolved` where the row is resolved.
- [ ] `test_phases.py`, `test_core_agreement.py` and `test_run_driver_command.py`: the new row in the literal tables, graph lists, indices and narrated lines they hold.

**Verification:**

- `tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_core_agreement.py` and `tests/test_run_driver_command.py` pass.
- With `R4` open the drive still hands off at `R4` before the gates and the docs row.
- The task engine's table is unchanged: the literal rows `test_phases.py` holds for it are unedited.

**Deviations from plan:** The plan counts three `test_engine_run.py` cases that expected a hand-off at `R5d` before any row. Four cases expected a hand-off at `R5d` with no docs row run, the fourth being the round Run gates pass that restarts the table; all four are restated.
