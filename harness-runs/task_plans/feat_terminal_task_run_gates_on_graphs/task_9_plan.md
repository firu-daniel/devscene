### Task 9 — Drive the gates from the command, after the interactive tests

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on through the gates. They stop at an open `E`, print `action: wait` while a round runs, and end in `action: done` with the first entry after `G` once the gates passed.

**Depends on:**

- Task 7: `run_gates_row` with `terminal` and `call_ends`; it raises `AgentsNeeded`, `WaitNeeded` or `PromptEdited`, or returns its outcome.
- Task 3: `WaitNeeded`, whose message says what the run waits for, and the record `hold_wait` wrote.
- Task 8: a fresh drive takes back a test fix's tick.

**Where this task stops.** The suites over `tests/task_planning_run.py` still expect a typed run to end after `C2f`. They are Task 10's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_terminal_task_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `terminal_run.py`: the task engine's `_TABLES` gains `RUN_GATES_PHASE`. The call gives the row a `call_ends` that turns true 300 seconds after the call began, not after the round did, because a call may commit and push first. A test-only environment variable, capped at that value as `PD_GATE_POLL_SECS` is, shortens it.
- [ ] `engine_run.py`: in a drive with a terminal, an open entry that no row owns and that stands before the next unresolved row is a hand-off naming it, not the fault `UNOWNED_OPEN_ENTRY`. Today that is `E` alone. The task prompt is screened first when a row ran in the drive, as at the last hand-off. `E` at `[-]` or `[x]` is passed over. A headless drive keeps the fault.
- [ ] `terminal_run.py`: `WaitNeeded` ends a call with `action: wait`, `waiting_for:` with the exception's line, and `then:` with the `returned` command and the new step token. It archives the pairs the call used, as a call that needs agents does, and commits no reports.
- [ ] Both module docstrings: what a typed task run drives, the two hand-offs, the new action, and that every row after `G` is the session's.
- [ ] `test_terminal_task_run.py`: each new action as literal lines. The cases: the last review's fix with `E` skipped goes on to the gates in the same call; with `E` open it ends in `next: E`, and `run` after `E` was ticked starts round 1; a wait, then a pass, ending in `next: Dd` or `next: Ds`; the writer's, the reviewer's and the implementer's blocks; every kind of question; each `reason:` the gates can stop with.

**Verification:**

- With `E` open, `run` starts no gate, however often it is typed.
- With `G` ticked, `run` hands nothing out, answers `done` with the first open entry, and leaves an uncommitted docs target list, statistics file and source file byte for byte as they were.
- `test_engine_run.py`: a resumed wait; a resumed writer; an edited prompt before the writer and before the hand-off at `E`; every headless case unchanged by this task.

**Deviations from plan:**

- **Assumption:** the test-only variable is named `PD_TERMINAL_CALL_SECS`, since the plan gives no name; reversible, as only tests set it.
- `test_engine_run.py` proves the resumed wait and the resumed writer over a stand-in for `run_gates_row` that raises `WaitNeeded` or `AgentsNeeded`. The real row is driven through the command in `test_terminal_task_run.py`.
- One headless case of `test_engine_run.py` gained an assertion, that the Run gates row is handed no `terminal`. No other headless case changed.
- In `test_terminal_task_run.py`, the older cases that ended in `next: G` now start with `G` ticked and end in `next: Ds`, because an open `G` starts a round.
