### Task 7 — Run the Run gates row in a typed run

**Goal:** `run_gates_row` takes a `TerminalDrive`: it stops when it needs an agent or while a round runs, and goes on in the next call, with the graph, functions, prompts and parks of a headless drive.

**Depends on:**

- Task 1: `run_gate_round(…, terminal=TerminalRound(call_ends, resumed, relaunched))`, which raises `GateRoundRunning(label, gate_round, relaunched)`.
- Task 2: `records/gate_lane.py` → `gate_verdict_path(state_dir, branch, gate_key, j)`, the repo-relative `.verdict` file whose deletion makes a typed run start the round again.
- Task 3: `WaitNeeded`, `TerminalDrive.hold_wait(flow, state)` and `wait_taken()`.
- Task 5: `prepare_gates`, `GuardedGatesFunctions`, and `leave_out` on `RunGatesFunctions`.
- Task 6: the state and restore of `GatesMemory`, `GatesPromptBuilder` and `GateFixLoop`, their `heartbeat`, and `leave_out` on `GateFixLoop`.

**Where this task stops.** The row works when it is given a drive. Task 9 adds it to the typed run's table.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/users_files_park.md` (new)
- `devscene-flow-host/tests/test_terminal_gates_row.py` (new)
- `devscene-flow-host/tests/test_gates_parks.py`

**Work:**

- [ ] `RunGatesRequest` gains `terminal: TerminalDrive | None = None` and `call_ends: Callable[[], bool]`. A fresh typed drive decides its entry as a headless one does, but calls `publish_landed` alone where that one calls `prepare_drive`, whose restore would remove the user's files. Before a walk that starts at `resolve` it calls `prepare_gates`; a refusal is a park raised by `task_run_gates resolve`, its title and body `gates_parks.users_files_park`'s, and no walk moves. A drive that `resumes` the flow continues the saved `Dispatch` or `Call` with no publish and no preparation. The docstring of `run_gates_run.py` states what differs with a drive, item by item.
- [ ] `gates_parks.py` owns the new question's text: a `Final` for `users_files_park.md`, a `Final` title, and `users_files_park(refusal: str) -> GatesPark`, which renders the template with the text `prepare_gates` returned. The row only calls it and writes the park. For the fresh-run step, `round_cap_exit_park` and `gates_exit_park` take an optional repo-relative path, by default `gate_commit_path`'s; with a drive the row passes `gate_verdict_path`'s. It reaches `gates_parks.py` through the existing `commit_path` keyword, so `rerun_note.md` and every headless and user-review question keep their bytes. The module docstring states the new park and which file `commit_path` names on each route.
- [ ] The executor stack is that of `host/loop_run.py`'s typed drive: `TerminalExecutor` and `TerminalSessions` in place of `ClaudeExecutor` and `NodeSessions`, `terminal.wrap` outermost, the limits, signals and counter passed through the drive, the prompt builder behind `require_screened_prompt`, and each return noted by `TaskFiles.returned` before its file is removed. A return that is owed is taken before any prompt is built.
- [ ] The row state is `{"memory", "prompt", "fix", "answers", "wait"}`; `wait` holds the running round's label and whether it was relaunched, and is `null` otherwise. `AgentsNeeded` leaves the row after the hand-out is recorded, `GateRoundRunning` becomes `WaitNeeded` after `hold_wait`. `RunGatesFunctions` takes the `TerminalRound` for `run_gate_round`, `None` in a headless drive. A resumed wait calls `wait_taken()` when the round's function starts, so STOP, the kill switch and PAUSE end the round as in a headless drive. A state that does not decode is a `ValueError` worded `BAD_ROW_STATE`.
- [ ] Every end saves `TaskFiles` and gives the used pairs to `TerminalDrive.note_consumed`, by the row's own rule for `consumed`: a finding's or a pending plan's pair only once its commit landed, every other pair of the graph once the walk moves.

**Verification:**

- `test_terminal_gates_row.py`, over the real graph and `plugin/` with a planted suite: a pass in one call; a round that outlasts two calls; a fail, then the writer, the reviewer, a revision, the plan's commit, a fix of two layers and the next round, one agent per call; each kind of park with its raiser and title; STOP between two calls of a running round; a prompt edited before the writer goes out raises `PromptEdited`. The round-cap question and the writer's questions name the round's `.verdict` file, and with an uncommitted file of the user's in the tree and no `.commit` in the lane, the answer alone starts no round, while the answer after deleting that file starts one.
- `test_gates_parks.py`: the literal title and body of `users_files_park`; every existing case passes unchanged.
- With `terminal` left at `None`, no argument, narrated line or order of steps of the headless row differs. `test_run_gates_run.py` and `test_run_gates_drive.py` hold that row and need no edit; the run's own gates run them.

**Deviations from plan:**

- `RunGatesFunctions` takes `terminal` as a function from a round's label to its `TerminalRound`, not one `TerminalRound`. One call can run several rounds, and only the round an earlier call left running is `resumed`.
- Two files outside the targets changed. `host/fix_loop.py` → `GateFixLoop` gains a read-only `notes`, which `GuardedGatesFunctions` needs. `host/terminal_loop.py`'s `_TakenReturns` is now `TakenReturns`, so the row uses it instead of a copy.
- **Assumption:** the title and wording of `users_files_park.md` follow `loop_templates/users_files_park.md`, since the plan gives no text; reversible, as nothing parses either.
- The headless row's own suites, `test_run_gates_run.py` and `test_run_gates_drive.py`, were not run here: deferred to the Run gates phase. That the headless row is unchanged rests on reading the diff and on the type check.
