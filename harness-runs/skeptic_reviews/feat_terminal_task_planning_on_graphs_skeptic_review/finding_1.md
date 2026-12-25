### 1. After a killed call, the next one commits a plan file the run had already recorded as the user's

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_files.py` (`_judged`) — `if start.situation == "other_route":` and `devscene-flow-host/src/devscene_flow_host/host/planning_run.py` (`run_planning`) — `call = _TerminalCall(terminal, start, resumes=terminal.resumes(flow))`
**Class:** Wrong behaviour
**Failure:** If a user edits a plan file, the call that then commits the UI-test plan is killed, and the user types `/devscene:branch-start-plan-autonomous` again, then `GuardedPlanningFunctions` lets `commit_task_plan` commit the user's edit without asking.

The task prompt requires that *"A change of the user's that the run did not make is neither discarded nor committed"*, and that a run interrupted at any step goes on correctly. Together these fail.

**Why it happens.** The saved walk moves at every step of a call, but the planning files record is written only at the end of the call (`vouch`). A call that dies in between (Ctrl-C, a closed terminal, a crash) leaves a walk whose digest is not the recorded one. `read_planning_start` then answers `other_route`, as if a headless run had gone on, and `_judged` counts every file as the run's. It does so even for a file that `record.users` names, so the run drops what it already knew.

**Why it is reachable.** A call makes a commit and then pushes it (`commit_ui_test_plan`, then `push_ui_test_plan`, then `commit_task_plan`), so there are seconds in which the walk has moved and the record has not been written.

**Proof.** A probe drove the suite's own planted run (`devscene-flow-host/tests/task_planning_run.py`) in the main checkout with `qa` on. It changed the committed story index while an agent was out, killed the call right after the UI-test plan's commit landed (`kill_at_commit("ui-test-plan", landed=True)`), and typed `run` again:

| Edit made while this agent was out | `users` in the record after the kill | The next `run` |
|---|---|---|
| the UI-test writer, no kill (control) | the story index | `action: ask` |
| the UI-test writer | the story index | `action: done`; the edit is in `chore: Add task plan for feat_x` |
| the UI-test plan's reviewer | none | `action: done`; the edit is in `chore: Add task plan for feat_x` |

With `_judged` patched in the second call to keep the files of `record.users`, the second row answered `action: ask` instead. Step 2 of the fix, which covers the third row, was confirmed by reading only.

The documented limits do not cover this. `planning_files.py`, `devscene-flow-host/README.md` and `docs/flow-graph-walker.md` name only an edit made *between* a killed call and the next, and `docs/cli.md` names no killed call at all. Both edits above were made before the killed call. Code review finding 2 is about a change of route, and changed text only.

**Fix:**

1. In `planning_files.py` → `_judged`, let a file the record names stay the user's in every situation:

   ```python
   if record is not None and rel in record.users:
       is_runs = False
   elif start.situation == "other_route":
       is_runs = True
   elif start.situation == "unknown" or record is None:
       is_runs = False
   else:
       is_runs = record.files.get(rel) == digest or _is_under(rel, written)
   ```

2. In `planning_run.py` → `run_planning`, write the record once before the walk can move, directly before the `try:` that calls `_run_walk`, so that an edit made while the last agents were out is recorded too:

   ```python
   # A call killed after the walk moved leaves this record, which still names the user's files.
   await vouch_for(() if start.record is None else start.record.out)
   ```

   `start` does not change, so every later judgement of the call stays as it is.

3. In `devscene-flow-host/tests/test_planning_files.py`, rename `test_after_a_record_of_another_walk_every_file_is_the_runs` to `test_after_a_record_of_another_walk_only_the_recorded_users_files_stay_the_users`, and assert `run.users(start) == (_STORY,)`: `_STORY` is in the record's `users`, `_TASK` is not.

4. In `devscene-flow-host/tests/terminal_docs_run.py`, give `drive_session_until_killed` the keyword `while_out: Mapping[int, Callable[[], None]] | None = None` and pass `while_out or {}` to its `_Session`, as `drive_session` does.

5. In `devscene-flow-host/tests/test_terminal_task_users_changes.py`, add one case over a run with `qa=True`, parametrized over the edit made while the UI-test writer is out and while its reviewer is out (`while_out` keys `5` and `6`, with parity off). Let `_Checkout` take a `qa` keyword and pass it to `TaskPlanningRun`. The case edits `STORY`, calls `kill_at_commit("ui-test-plan", landed=True)`, drives until killed and drives again with no agent left to answer. Assert that the second drive ends in `ask` with `_ASKED.format(path=STORY)` in its question, that `STORY` still holds the user's text, and that no commit added it.

6. Bring the text in line:
   - `planning_files.py`, module docstring. Replace the `other_route` bullet with "`other_route`: the walk moved with no record of it, by a headless run or a killed call, so every file is the run's but those the record's `users` names." Extend the `users` part of the rule to say it holds in this situation too. In *"Deliberately not covered"*, add that a file the record names as the user's, which a headless run committed and then changed again, is asked about once more.
   - `planning_run.py`, module docstring. In the bullet that opens *"When `AgentsNeeded` passes, `vouch` is called"*, say that `vouch` is also called once before the walk moves, with the record's `out`.
   - `devscene-flow-host/README.md`. Under **The record.**, replace "It is written at the end of every call that reaches the planning row" with "It is written at the start and at the end of every call that reaches the planning row". Under **How they are told apart.**, replace "a headless run went on in between and every file is the run's" with "a headless run went on in between or a call was killed, and every file is the run's but those the record lists as the user's".
   - `docs/cli.md`, **Changing routes.** Replace "counts every uncommitted plan and review file as the run's and commits it without asking" with "counts every uncommitted plan and review file as the run's and commits it without asking, except one that an earlier session already found to be yours".

Run only the test files this fix edits.

**Deviations from plan:**

- `docs/cli.md`, **Changing routes.** The next sentence, "A headless run that takes over in a run copy does the same", is reworded too: it now says the headless run commits every such file with no exception. A headless run never reads the record (`planning_run.py` → `run_planning`, `if terminal is None`), so "does the same" would have promised the new exception falsely.
