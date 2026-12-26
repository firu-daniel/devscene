### Task 6 — Run the fix-planning row in a typed round

**Goal:** `run_fix_planning_row` drives the `user_review_fix_planning` graph in a terminal. It stops when it needs the writer or the round's gates, and a later call goes on with what they returned, through the functions and prompts of a headless run.

**Depends on:**

- Task 2: `fix_plan_run_files`, `read_fix_plan_start`, `GuardedFixPlanFunctions(…, before_final_commit=…)`, and from Task 1 `users_files(…, kind=, taken=)`, `users_files_under(…, paths=, taken=)` and `vouch(…, out=, taken=)`.
- Task 3: `act_on_fix_plan_exit(users_files=…)`.
- Task 4: `require_screened_round(repo_root, state_dir, branch)`, which raises `PromptEdited`.
- Task 5: `FixPlanExecutor(hand_out=WriterHandOut(owed, users_files))`, `UsersFilesInTheWay` and `resumed_fix_plan_entry(…, appended=…)`.
- What is there already: `host/terminal_drive.py` → `TerminalDrive`, `TerminalSessions`, `TerminalExecutor` and `AgentsNeeded`. `host/planning_run.py` → `run_planning` is the model for the order of the steps.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_run.py`
- `devscene-flow-host/tests/test_terminal_fix_planning.py` (new)

**Work:**

- [ ] The start, when `RowRequest.terminal` is set. First `require_screened_round`, unless a return is owed and the ledger still holds the active round. Then `read_fix_plan_start`, once, before the walk moves, and one `vouch` with the record's `out`. A call that `resumes` the flow skips the kill switch, STOP, the counter reset, the publish and the restore, and takes `resumed_fix_plan_entry`. Any other takes the steps in today's order, but at a start at the round it restores only when no file of the user's is among the writer's files, and else asks as below.
- [ ] The run: `terminal.wrap` goes outside `FixPlanExecutor`, then `PlanningExecutor`, then `TerminalExecutor` with the same `FixPlanPromptBuilder`, behind a builder that asks `require_screened_round` before it builds a prompt. Limits, signals and counter pass through the drive. `GuardedFixPlanFunctions` stands before `FixPlanFunctions`, also for the calls a halt still makes.
- [ ] `UsersFilesInTheWay` becomes one park, written by `park_once` and raised by the graph's `commit_lessons` node, so that its answer never reaches the writer as a ruling. Its body is a new template in `fix_plan_templates/`, opening as every fix-plan park does, naming the files and saying to commit them or move them away, then answer. Answered, the walk goes on at the writer and the files are looked at again.
- [ ] The row's state between two calls is `{"returns": …, "appended": […]}`: every agent's last return document, so that a question, a blocker and the closing counts quote an agent an earlier call heard, and the numbers of the pairs the writer's prompt carried. One that does not decode is a `ValueError` worded `BAD_ROW_STATE`. When `AgentsNeeded` passes, call `vouch` with the nodes going out, then `hold`. At every other end, an exception included, call `vouch` with none.
- [ ] `consumed`: as today, and where an exception ends the call, the same pairs go to `TerminalDrive.note_consumed`. A pair a writer carried counts once `HEAD`'s answers record lists it. Update the module docstring.

**Verification:**

- `test_terminal_fix_planning.py`, over the real graph and a planted repository: a writer, then the gates in one call, then the finished plan; with `phases.parity` on, two gates; a FAIL round and its revision; one gate's refused file, after which it goes out alone; a writer's questions, answered, whose next prompt carries the pair; the round limit answered; a plan with no findings.
- A user's line in `lessons.md` before the writer goes out, and one made while the gates of a FAIL round are out: one question each, the line kept, and after the user's own commit the run goes on.
- A review file edited while the gates are out: their returns are taken and the round is committed, then `PromptEdited`, with no agent handed out.
- A newer review file while the writer is out: `PromptEdited`, with nothing committed for the older round.

**Deviations from plan:**

- `read_fix_plan_start` runs just before the opening `require_screened_round`, not after it. A `PromptEdited` raised there is an end of the call too, and `vouch` with none needs the start value. Without it the record would still name the older round's writer as out, and the user's next line in `lessons.md` would count as that writer's and be put back to `HEAD`. The opening `vouch` with the record's `out` still follows the check.
- `host/planning_run.py` is edited although it is no target: its private `_TakenReturns` is now the public `TakenNodes`, which this row uses instead of a copy. Its behaviour is unchanged.
- **Assumption:** the new park adds no observation, because the plan names none and Task 15 owns what the round observes. Adding one is a single call in `_ask_about`.
