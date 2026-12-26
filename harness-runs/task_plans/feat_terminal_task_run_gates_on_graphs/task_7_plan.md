### Task 7 — Run the Run gates row in a typed run

**Goal:** `run_gates_row` takes a `TerminalDrive`: it stops when it needs an agent or while a round runs, and goes on in the next call, with the graph, functions, prompts and parks of a headless drive.

**Depends on:**

- Task 1: `run_gate_round(…, terminal=TerminalRound(call_ends, resumed, relaunched))`, which raises `GateRoundRunning(label, gate_round, relaunched)`.
- Task 3: `WaitNeeded`, `TerminalDrive.hold_wait(flow, state)` and `wait_taken()`.
- Task 5: `prepare_gates`, `GuardedGatesFunctions`, and `leave_out` on `RunGatesFunctions`.
- Task 6: the state and restore of `GatesMemory`, `GatesPromptBuilder` and `GateFixLoop`, their `heartbeat`, and `leave_out` on `GateFixLoop`.

**Where this task stops.** The row works when it is given a drive. Task 9 adds it to the typed run's table.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/users_files_park.md` (new)
- `devscene-flow-host/tests/test_terminal_gates_row.py` (new)

**Work:**

- [ ] `RunGatesRequest` gains `terminal: TerminalDrive | None = None` and `call_ends: Callable[[], bool]`. A fresh typed drive decides its entry as a headless one does, but calls `publish_landed` alone where that one calls `prepare_drive`, whose restore would remove the user's files. Before a walk that starts at `resolve` it calls `prepare_gates`; a refusal is a park raised by `task_run_gates resolve` with the new template, and no walk moves. A drive that `resumes` the flow continues the saved `Dispatch` or `Call` with no publish and no preparation.
- [ ] The executor stack is that of `host/loop_run.py`'s typed drive: `TerminalExecutor` and `TerminalSessions` in place of `ClaudeExecutor` and `NodeSessions`, `terminal.wrap` outermost, the limits, signals and counter passed through the drive, the prompt builder behind `require_screened_prompt`, and each return noted by `TaskFiles.returned` before its file is removed. A return that is owed is taken before any prompt is built.
- [ ] The row state is `{"memory", "prompt", "fix", "answers", "wait"}`; `wait` holds the running round's label and whether it was relaunched, and is `null` otherwise. `AgentsNeeded` leaves the row after the hand-out is recorded, `GateRoundRunning` becomes `WaitNeeded` after `hold_wait`. `RunGatesFunctions` takes the `TerminalRound` for `run_gate_round`, `None` in a headless drive. A resumed wait calls `wait_taken()` when the round's function starts, so STOP, the kill switch and PAUSE end the round as in a headless drive. A state that does not decode is a `ValueError` worded `BAD_ROW_STATE`.
- [ ] Every end saves `TaskFiles` and gives the used pairs to `TerminalDrive.note_consumed`, by the row's own rule for `consumed`: a finding's or a pending plan's pair only once its commit landed, every other pair of the graph once the walk moves.
- [ ] The docstring of `run_gates_run.py`: what differs with a drive, item by item.

**Verification:**

- `test_terminal_gates_row.py`, over the real graph and `plugin/` with a planted suite: a pass in one call; a round that outlasts two calls; a fail, then the writer, the reviewer, a revision, the plan's commit, a fix of two layers and the next round, one agent per call; each kind of park with its raiser and title; STOP between two calls of a running round; a prompt edited before the writer goes out raises `PromptEdited`.
- With `terminal` left at `None`, no argument, narrated line or order of steps of the headless row differs. `test_run_gates_run.py` and `test_run_gates_drive.py` hold that row and need no edit; the run's own gates run them.
