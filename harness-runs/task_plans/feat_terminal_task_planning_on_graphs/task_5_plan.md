### Task 5 — Let the planning row stop for its agents and go on

**Goal:** `run_planning` drives the `task_plan_writing` graph in a terminal: it stops when it needs the writer or a round's reviewers, and a later call goes on with what they returned, through the same functions and prompts as a headless run.

**Depends on:**

- Task 1: `TerminalSessions(run_reports=…, returns=…)`, its `return_documents()`, and `TerminalDrive`'s `resumes(flow)`, `row_state()`, `wrap`, `limits`, `signals`, `counter`, `hold(flow, state, checklist=None)`.
- Task 3: `read_planning_start(repo_root, state_dir, branch) -> PlanningStart`, which judges by the record and the saved walk as they stand when it is called; `GuardedPlanningFunctions(inner, start, …)`; `users_planning_files(repo_root, state_dir, branch, start, *, kind, taken)`; and `vouch(repo_root, state_dir, branch, start, *, out, taken)`. The last three judge by `start` and never by the walk as it is by then.
- Task 4: `act_on_exit(users_files=…)`, which the engine calls with the callable this task puts on the outcome.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`
- `devscene-flow-host/tests/test_terminal_planning.py` (new)
- `devscene-flow-host/tests/test_planning_entry.py`

**Work:**

- [ ] `PlanningRequest.terminal: TerminalDrive | None = None`. With it, `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`, with the same `CorePromptBuilder`. The order from the outside in is `_RoundRecorder`, `terminal.wrap`, `PlanningExecutor`, `TerminalExecutor`, so a replayed result still counts as dispatched and a refused round file is stored as the failure it became. Limits, signals and counter pass through the drive, and `KillSwitchSignals` wraps the file signals; a stop with the kill switch present is `kind="kill_switch"`.
- [ ] The start, with a terminal. On a resumed and on a fresh call alike, `run_planning` first calls `read_planning_start`, once, before any check that can end it and before the walker is opened, the entry decided, or `start_run` / `continue_run` called. When the drive `resumes` the flow, skip the kill switch, STOP, the counter reset and the publish, and take `resumed_entry(walker, …)`, new in `planning_entry.py`: the saved `Dispatch` or `DispatchSet` continued with `outcome=None`, with the writer pairs when its first node declares `prompts`. Otherwise run `publish_landed` alone, never `prepare_drive`: the restore would put back the user's files. Then decide the entry as today, with `discard_walk=False`.
- [ ] The row's state between calls is `{"returns": …, "appended": …}`: `return_documents()`, so that a question or an escalation quotes an agent an earlier call heard, and the node and indices of the answered pairs its prompt carried. When that node's result is `Completed` in a later call, those indices are the outcome's `consumed`. A state that does not decode is a `ValueError` worded `BAD_ROW_STATE`. With a terminal, a pair whose function park this walk continued from is `consumed` too, so an old answer never opens a later park at the same node.
- [ ] `PromptEdited`, raised in place of a hand-out: the prompt builder is wrapped so that, before it builds, the task prompt's SHA-256 on disk must be one the ledger's `screened:` lines hold for it. A return that is owed is taken first, since no prompt is built for it.
- [ ] When `AgentsNeeded` passes, call `vouch` with the nodes going out as `out`, then `hold`; at every other end, `PromptEdited` included, call `vouch` with none. `GuardedPlanningFunctions` stands before `PlanningFunctions`, and `PlanningOutcome.users_files` carries the callable for `act_on_exit`. The guard, that callable and every `vouch` take the one `PlanningStart` read at the start. When the engine calls `run_planning` a second time in one call, after `PromptEdited`, it reads a new one, which finds the record the first pass's `vouch` wrote and so judges the same files the user's. Without a terminal nothing in this module changes its behaviour.

**Verification:**

- `test_terminal_planning.py`, over the real graph with a planted repository: a writer, then all three gates handed out by one call, then the round's commit; one gate's refused round file, after which that gate alone goes out again; a FAIL round and its revision prompt naming the findings files; `no_ui`; a writer's questions, answered, whose next prompt carries the pair and whose index is `consumed` only once that writer returned.
- An untracked file outside the state directory is still there after a fresh start in a run copy the restore script would clean.
- The story index edited while the three gates are out: the call that takes their returns makes no round commit and parks with the guard's text naming that file. The same with a story index written by hand before the first call, once the writer and the gates have returned.
- A prompt edited while the gates are out: their returns are taken and the round is committed, then `PromptEdited`, and no agent is handed out.
- `test_planning_entry.py`: `resumed_entry` for a writer with pairs, a writer without, and a set.

**Deviations from plan:**

- `KillSwitchSignals` moved from `host/row_walk.py` to `host/run_control.py`, and `BAD_ROW_STATE` from `host/single_row.py` to `host/terminal_record.py`. Both old modules import `planning_run`, so importing them there would be a cycle. `row_walk` re-exports the class, as `run_exits` does a name of its own; the two importers of the constant and one docstring citation name the new owner. No behaviour changes.
- A story index alone on disk makes the walk start at `plan_round`, not at the writer. The verification case with a hand-written story index therefore plants an answered writer pair, so that the writer and the gates both go out.
- **Assumption:** `vouch` is also called when any other exception ends the call, not only `PromptEdited`. Without it a walk that moved before the exception would read as a headless run's at the next call, and the user's files as the run's. Reversible: one `except` clause.
- **Assumption:** when an exception ends the call, `AgentsNeeded` included, the row passes the pairs it consumed to `TerminalDrive.note_consumed` itself, because no outcome reaches the engine. Reversible: `note_consumed` keeps each index once, so Task 6 may note them too.
- **Assumption:** `resumed_entry` raises `ValueError` when the saved step is neither a `Dispatch` nor a `DispatchSet`. The command already refuses a hand-out whose walk changed. Reversible: no caller but `run_planning`.
