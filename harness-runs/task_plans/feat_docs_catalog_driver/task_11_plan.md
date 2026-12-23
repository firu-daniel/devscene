### Task 11 — Run the documents graph as one row

**Goal:** Walk `docs_catalog_documents` once through the shared single-row runner, and answer whether the run may go on or an entry was left open.

**Depends on:**

- Task 3: the graph, with the functions `next_catalog_entry`, `commit_catalog_entry` and `leave_catalog_entry`.
- Task 6: `DocsDocumentsExecutor` with `phase` and `keep_gaps`.
- Task 7: `CatalogPromptBuilder` and `CatalogState`, whose `left` says that an entry stayed open.
- Task 9: `NextCatalogEntry.run()`. Task 10: `CatalogCommits.save()` and `.leave()`.

**Where this task stops.** The engine does not call the row yet. Task 12 adds it to the phase table and decides when it runs.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/core_agreement.py`, `test_core_agreement.py`, `test_run_driver_command.py`
- `devscene-flow-host/tests/test_catalog_run.py` (new)

**Work:**

- [ ] Add `CatalogFunctions`, a GraphScene `FunctionHost` over the three functions, with `CATALOG_FUNCTIONS`, the table of their step-mode outcomes: `write`, `committed` and `left`.
- [ ] Add `run_catalog_row(request: RowRequest) -> RowOutcome` over `run_single_row`, composing the executor as `host/docs_survey_run.py` does. It passes the docs engine's re-entry command, the pause phase `docs`, and `worked_in_this_drive=True`, because the start has already run a session and so no step is exempt from the job's time check. The executor gets `phase="docs"`, and `keep_gaps` from `phases.parity`.
- [ ] Add `unfinished` to `StopKind`: the run ended with an entry left open. A walk that ends with `state.left` set is that kind; any other end stays `handed_off`. In `run_driver.py`, `STOP_WORDS` answers it as `stopped: unfinished`, status `3`, and the module docstring says when.
- [ ] In `core_agreement.py`, add the flow to `CORE_FOR_FLOW`, its core being `plugin/instructions/docs_orchestration_instructions_autonomous.md`, and to `_FUNCTION_TABLES`. Say in check 14's rule that its commit function owes no `landed_wrong` edge, because a refused commit leaves the entry open. Load the real graph in `test_core_agreement.py` and hold it to every check.
- [ ] Test the row with stub sessions: a document written, reviewed and committed; a writer's blocker, which gives `unfinished`; a pause between two steps; a job with too little time before a dispatch, which gives `budget`; and an unanswered park of this graph, which stays parked.

**Verification:**

- `test_catalog_run.py`, `test_core_agreement.py` and `test_run_driver_command.py` pass.
- No row but this one can return `unfinished`.
