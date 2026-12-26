### Task 5 — Run the docs row in a typed run

**Goal:** `run_docs_row` works with a `TerminalDrive`: it hands each agent out, goes on with its return in a later call, uses each answer once and keeps the user's files, over the same graph, functions and prompt builders as a headless run.

**Depends on:**

- Task 1: `docs_row_state(survey, documents)` and `restored_docs_row(flow, stored)` in `host/docs_row_state.py`.
- Task 4: `GuardedDocsFunctions` around the row's functions and `ScreenedExecutor` around its executor, in `host/terminal_docs_phase.py`.

`run_single_row` already continues a saved dispatch for a terminal, and puts `TerminalSessions`, the limits, the signals, the counter and `terminal.wrap` in place. `host/catalog_run.py` → `run_catalog_row` is the row to follow.

**Where this task stops.** The command does not drive this row yet; Task 6 adds it to the table.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/tests/test_terminal_docs_row.py` (new)

**Work:**

- [ ] `_executor`: with a terminal, one `TerminalExecutor` stands where `ClaudeExecutor` does, with the same contracts and the same prompt builder chosen by node, and no agent flags, MCP file or session environment is built. Its `heartbeat` is `docs_documents_dispatch.py` → `agent_heartbeat`, so the line carries the number of revisions as a headless run's does. `ScreenedExecutor` goes outside the executor chosen by node.
- [ ] `run_docs_row`, when `terminal.resumes(flow)`: both states come from `restored_docs_row(flow, terminal.row_state())` before anything runs, and the `users_paths` of the record on disk are what `DocsDocumentsExecutor`'s `may_put_back` refuses, as in `run_catalog_row`. A row that starts fresh reads neither.
- [ ] On `AgentsNeeded`, and on `PromptEdited`, the row gives the answered pairs it has used to `TerminalDrive.note_consumed`; on `AgentsNeeded` it also calls `hold` with `docs_row_state(…)` and `checklist=None`. Both exceptions go on. The pairs are those the ended row reports today: every pair raised at the graph's nodes, less those raised at `switched_off`, plus `used_phase_off_answers`. Move the choice of the graph's own pairs in `run_single_row` into a function both use. A `HeldPushError` notes nothing, as a headless run reports none then.
- [ ] `GuardedDocsFunctions` stands before `DocsSurveyFunctions` only with a terminal.
- [ ] Both module docstrings: what differs with a terminal, and that an answer about the switched-off phase is archived once `settle_docs_phase_off` acted on it, so an agent that reports the phase off later asks again.

**Verification:**

- `test_terminal_docs_row.py`, over the real graph and the real `plugin/`, with a new `TerminalDrive` for each call, from the survey to the tick of `Dd`: a survey, a document that fails its review once and is revised, a second document, the `INDEX`. Every prompt equals the block of `docs_phase_instructions.md` with its values filled in, written out as a literal.
- An answer that fails its check is handed out again with the same prompt, and the third failure closes the target.
- A writer names a file the user had open before it went out: the file's bytes stay. It names one it made itself: that file is put back.
- `phases.docs` turned off while a writer is out, answered with the phase on and with it off: the pair is consumed once, and a survey agent that reports the phase off after that asks again.
- A row state that does not decode is the `ValueError` of `restored_docs_row`, with nothing on disk changed.
