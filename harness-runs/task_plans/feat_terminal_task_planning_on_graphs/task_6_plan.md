### Task 6 — Drive the task engine's start and planning from a terminal

**Goal:** `run_engine` takes a terminal on the `task` engine too: it runs the setup row and the planning row, goes on in the row that waits for an agent, and hands off at the first open step once planning is resolved.

**Depends on:**

- Task 1: `TerminalDrive.note_consumed(indices)` and `abandon()`.
- Task 2: the setup row run with `SetupRequest.terminal` on the `task` engine.
- Task 5: `PlanningRequest.terminal`, `PlanningOutcome.users_files` and `PromptEdited`.
- Task 4: `act_on_exit(users_files=…)`.

**Where this task stops.** The caller passes `table=(PLANNING_PHASE,)` with `graph_files` over the whole task table, so the graph digest is the one a headless run computes. Task 7 is that caller. No end-of-run check runs.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] A terminal is accepted on `docs` and `task`; `user_review` stays a `ValueError` worded `TERMINAL_ENGINE`. The planning row is handed `request.terminal`, and its `act_on_exit` call the outcome's `users_files`.
- [ ] A drive that resumes a row's flow takes no kill-switch, STOP or held-push step of the start again; the branch check stays. Resumed at the setup row, it runs that row, then the graph-change gate, then the table. Resumed at the planning row, it goes straight to the table, with no gate and no setup row before it. Any other drive takes the steps in today's order.
- [ ] `PromptEdited` out of the planning row is narrated as `the task prompt changed since it was screened; it is screened again before the run goes on`. The drive then calls `abandon()` and runs the setup row and the table again in the same call. The saved planning walk is kept, so nothing the round had committed is repeated; a set that was partly answered goes out again whole.
- [ ] With a terminal and the table resolved, the ledger's first open entry is no fault: the outcome is `handed_off` with the new field `EngineOutcome.next_entry` naming it, `None` when no entry is open, narrated `hand-off: next <entry>` or `next done`. Without a terminal, step 9 and the outcome stay as they are.
- [ ] With a terminal, every index added to `consumed` also goes to `note_consumed`, since `AgentsNeeded` leaves no outcome; and on the `task` engine a finished row's reports are committed by `commit_run_reports`, which compares with `HEAD`, because the report may have been written by an earlier call. Update the module docstring with these rules.

**Verification:**

- `test_engine_run.py`: a fresh drive stopping at the screen's reviewer; the same drive resumed through setup into the first writer; one resumed at the planning row, with no gate, setup or push call recorded; planning resolved with `A` open, with `Bg` as the first open entry, and with nothing open; a prompt edited in between, screened, with the saved walk kept; `user_review` with a terminal refused.
- The run reports commit follows the task-plan commit when the writer returned in an earlier call.
- The headless cases of the file pass unchanged.
