### Task 12 — Drive the documents row after the start

**Goal:** Have the run driver walk the documents row once a docs catalog run's start has passed, and hand off to the engine session only when no entry but the `INDEX` is open.

**Depends on:**

- Task 5: `host/catalog_ticks.py` → `reopen_uncommitted_ticks(repo_root, state_dir, branch)`, which returns the box lines it opened.
- Task 11: `host/catalog_run.py` → `run_catalog_row(request: RowRequest) -> RowOutcome`, whose kinds include `unfinished`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (docstring)
- `devscene-flow-host/tests/core_agreement.py`, `test_core_agreement.py`, `test_phases.py`, `test_engine_run.py`, `test_run_driver_command.py`
- `devscene-flow-host/tests/docs_catalog_drive_run.py`, `test_docs_catalog_setup_drive.py`, `test_docs_catalog_setup_interruptions.py`

**Work:**

- [ ] Give `PHASE_TABLES["docs"]` one row, `DOCS_CATALOG_PHASE`: flow `docs_catalog_documents`, no ledger entry, narration `[catalog-drive] `. Check 15 of `core_agreement.py` then holds the `docs` engine's rows to owning no ledger id, and a graph that routes one is a finding, as for a setup row. In `engine_run.py`, add an adapter over `run_catalog_row(_single_row_request(…))`, registered in `_ROW_RUNNERS` under `DOCS_CATALOG_PHASE.flow`. The row has no resolved check, because it owns no ledger entry: it is walked on every launch.
- [ ] In `run_engine`, on the `docs` engine alone, in this order: after the branch check, `reopen_uncommitted_ticks`, one narrated line per box opened; the setup row as today; then the saved walk of each table row is discarded (`discard_walk`), so a changed graph is never continued and every launch enters at `next`; then the row, by the runner `_ROW_RUNNERS` holds for its flow, through `_committing_reports`. Any kind but `handed_off` is returned at once, with both rows' `consumed`.
- [ ] After a `handed_off` row, reset the dispatch counter (`FileDispatchCounter.reset`) and hand off at `NEXT_CHECKLIST`. The engine session's ceiling of 700 dispatches then counts its own and not the driver's.
- [ ] Keep the kill switch and STOP exits narrated as today, under `[setup-drive] `: `_act_before_rows` picks the table's first row, which this engine now has. Update the docstrings of the three source modules where they say that the `docs` engine has no phase row or that its drive is the start alone.
- [ ] In `docs_catalog_drive_run.py`, tick the `search` entry of `OPEN_CHECKLIST`, so the start's suites keep testing the start alone. In `test_engine_run.py`, cover: the order above, with a planted uncommitted tick that no commit then holds; an `unfinished` row, which hands off nothing; the counter after a hand-off; and a `task` and a `user_review` drive that call none of this. Update the expectations in the other suites named above.

**Verification:**

- Every suite named in the targets passes.
- In `test_engine_run.py`, no expectation of a `task` or `user_review` case changes.

**Deviations from plan:**

- **Assumption:** a box opened again is narrated as `[run-drive] checklist: opened again, since no commit holds its tick: <box line>`. Reversible: the plan gives no wording, and nothing parses the line.
