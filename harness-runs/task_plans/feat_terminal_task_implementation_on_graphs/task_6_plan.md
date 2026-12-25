### Task 6 — Let the implementation row stop for its agent and go on

**Goal:** `run_entry_loop` drives the `task_implementation` graph in a terminal: it stops when it needs a task's implementer, a later call goes on with what that agent returned, and the user's files are neither committed nor lost.

**Depends on:**

- Task 2: `TaskFiles(repo_root, state_dir, branch, walker, *, resumes)` with `hand_out(unit)`, `returned()`, `to_undo()`, `for_commit(index)`, `ask(paths)`, `closed()`, `save()` and `leave_out_file()`. `to_undo` and `for_commit` answer the run's paths and the *shared* ones, which hold changes of both. With no task open, `save()` records every present change as the user's.
- Task 3: `set_aside(repo_root, state_dir, branch, rels)`, which returns the folder of the copies, and `reopen_index_ticks(repo_root, index)`.
- Task 4: `EntryLoopFunctions(leave_out=…, picked=…)`, and `state()` / `restored(…)` of `UnitNotes` and `EntryLoopExecutor`.
- Task 5: `TerminalExecutor(heartbeat=…)` and `require_screened_prompt`, which raises `PromptEdited`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`
- `devscene-flow-host/tests/test_terminal_loop.py` (new)
- `devscene-flow-host/tests/test_loop_entry.py`

**Work:**

- [ ] `LoopRequest.terminal: TerminalDrive | None = None`, a `ValueError` with a `generator` or `fix_items`. With it, `run_entry_loop` builds `TaskFiles` before anything moves the walk. A drive that resumes the flow takes no kill switch, STOP, counter reset or publish again, and enters by `loop_entry.py` → `resumed_loop_entry`: the saved `Dispatch` continued with `outcome=None`, any other saved step a `ValueError`. Any other drive calls `publish_landed` alone, never `prepare_drive`, whose restore would remove the user's files, then `decide_loop_entry` as today.
- [ ] `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`, with `terminal.wrap` outside `EntryLoopExecutor`; limits, signals and counter pass through the drive, `KillSwitchSignals` inside, and a stop with the kill switch present is `kind="kill_switch"`. The prompt builder first calls `require_screened_prompt`. The heartbeat is the line a headless run logs, `[A · Task 3 · <layer> · iter 0] → layer-implementer`, which is then not printed as a note too. Taking a return calls `returned()` before the return file is removed.
- [ ] `GuardedLoopFunctions` stands before `EntryLoopFunctions` and saves `TaskFiles` before each function runs, after its own checks and repairs below, so that the record on disk when the walk leaves `pick` names the user's files. A refusal, or an exception of its own checks, is `Failed("agent", …)`, which the graph asks about; paths in it go through `machine_path_cleaner`.
  - At `pick_entry`: `reopen_index_ticks`; a story index that still differs from `HEAD` refuses, asking the user to commit it. Then, with a task open: shared paths refuse once, after `ask`, saying that the task's part should be taken out and that what the files hold at the answer is taken as the user's. The run's paths go through `set_aside`, with a note naming the task, the files and the folder of the copies. Then `closed()`.
  - At `commit_entry`: shared paths refuse once, after `ask`, saying that the commit takes these files whole, that the user should commit or take out their own part, and that what the files hold at the answer goes into the task's commit. The user's paths go into `leave_out_file()`. When the user committed an asked file themselves, the commit does not demand work. A landed commit calls `closed()`.
- [ ] Between two calls the row's state is the picked entry and the two `state()` values; one that does not decode is a `ValueError` worded `BAD_ROW_STATE`. When `AgentsNeeded` passes: `hand_out` with the task's label, `save`, then `terminal.hold(flow, state, checklist=None)`. At every other end, an exception included, `save`.
- [ ] Answers: `UnitAnswers` is built with `function_parks=True` over the answered pairs less those raised by a function node other than `commit`, so that an answer about a task whose commit found no work reaches that task too, and one raised at `push`, after which the open task is already the next one, reaches none. A kept pair is used once its task's commit lands. Every other pair a function node of this graph raised is used when the walk starts or goes on. Where an exception ends the call, `AgentsNeeded` included, the used ones go to `terminal.note_consumed`.

**Verification:**

- `test_terminal_loop.py`, over the real graph and a planted repository, with literals: two tasks, one hand-out each, the first committed by the call that takes its return and hands out the second; `prohibited` and `park_point_landed`; a blocker, its question, and its answer in that task's next prompt and no other; three undelivered returns; a failed attempt handed out again with the first `users`; a commit that failed, answered and made again with the same files; a held push.
- A file the user had changed, the same one the agent changed too, and one of an interrupted task: what is committed, asked, put back and copied.
- A prompt edited while the agent is out: its task is committed without the prompt, then `PromptEdited`, and no agent goes out.
- Without a terminal, `run_entry_loop` runs the same calls as before; `test_loop_entry.py` gains only the resumed entry.

**Deviations from plan:**

- At `pick_entry`, a file of the task's with a git `filter` attribute is asked about with the shared ones instead of going to `set_aside`, which refuses it. Task 2's note names the case: an unchanged Git LFS file after a headless run stopped inside a task would otherwise be refused after every answer.
- **Assumption:** a commit that landed wrong closes the task too, since its files are at `HEAD`. Reversible: one outcome in `GuardedLoopFunctions.run`.
- That the drive without a terminal makes the same calls as before was checked by reading the diff. `test_loop_run.py`, which holds it, is a file this task does not edit, so its run is deferred to the Run gates phase.
