### Task 1 — Let a terminal drive record reports, remember used answers and drop a step

**Goal:** Give `TerminalDrive` and `TerminalSessions` the three things a task run's planning needs and a docs catalog run did not: an agent's report recorded once, the answers a call used, and a step that can be dropped.

**Where this task stops.** It changes no row, engine or command. Task 5 passes the reports target and seeds the return documents, Task 6 calls `note_consumed` and `abandon`, and Task 7 reads `consumed()`. A docs catalog run passes none of the new values and behaves as before.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py`
- `devscene-flow-host/tests/test_terminal_drive.py`

**Work:**

- [ ] `TerminalSessions.__init__` takes `run_reports: RunReportsTarget | None = None` and `returns: Mapping[str, Mapping[str, object]]`, empty by default. It hands the first to `NodeSessions` and starts `_returns` from the second, so `return_document(node)` answers for an agent an earlier call took the return of. A public `return_documents()` gives them all as a read-only mapping.
- [ ] `TerminalSessions.record`, for a fresh `Launch` whose result is `Completed`, calls the inherited `_record_report` with the agent and the return document this call took. A replayed launch records nothing, so one return is one report, however many calls replay it.
- [ ] `TerminalDrive.note_consumed(indices)` and `consumed() -> tuple[int, ...]`: the clarification pairs a call has used, first-seen order, without duplicates. They live for one call and are not written to the terminal record.
- [ ] `TerminalDrive.abandon()`: forgets the step's members, their results, the pending agents, the flow and the counted dispatches, so that the next set GraphScene clears starts a new step with nothing stored. It touches no file.
- [ ] Update the module docstring: the rule for each of the four, and the **Deliberately not covered** entry that says run reports are not written, which now holds for observations only.

**Verification:**

- `test_terminal_drive.py`: a `task-plan-writer` return with `corpus_staleness` leaves `returns: 1` in the record after its own call, and still `1` after a later call that replays it.
- A gate's return adds no report, and with no target no record file exists.
- `consumed()` over overlapping `note_consumed` calls; `abandon()` followed by a new set, whose first agent is handed out with no stored result and the next free dispatch number.
- The cases already in the file pass unchanged.
