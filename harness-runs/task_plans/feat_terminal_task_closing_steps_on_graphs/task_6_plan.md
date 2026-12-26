### Task 6 — Run the statistics row in a typed run

**Goal:** `run_statistics_row` works with a `TerminalDrive`: it hands the statistics writer out with the headless prompt, goes on with its return in a later call, and keeps a statistics file the user changed.

**Depends on:**

- Task 4: `users_closing_changes(repo_root, state_dir, branch, *, main_repo, home, observations, graphs)`, called here with `request.main_repo` and `request.environ.get("HOME")`, and the record's `note` and `forget`. A changed statistics file is the run's when the record holds its digest, or when it holds none and the row's saved walk stands at `write` or `commit`.
- Task 5: `GuardedClosingFunctions` in `host/terminal_closing.py`, with its table of which file each function touches.

`host/docs_survey_run.py` → `run_docs_row` is the row to follow for the hand-out, and its `ScreenedExecutor` (`host/terminal_docs_phase.py`) is reused.

**Where this task stops.** The command does not drive the row yet; Task 8 adds it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_closing.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_closing_templates/users_changes.md` (new)
- `devscene-flow-host/tests/test_terminal_statistics_row.py` (new)

**Work:**

- [ ] `statistics_executor`: with a terminal, a `TerminalExecutor` with the same contracts and the same `CorePromptBuilder` stands inside `StatisticsExecutor`, no agent flag, MCP file or session environment is built, and `ScreenedExecutor` goes outside.
- [ ] The graph starts at the agent, and a refusal there would route to the tick and lose the statistics. So the question comes before the walk: with a terminal that does not resume the row, no open park of the row, and `Ds` open, a user's change in the statistics file is a park raised by the graph's `write` node, its text the new template over the file's path. The answer has the file checked again, and only then does the walk start. A check that fails is asked about the same way.
- [ ] The record: `forget` the file when the writer goes out, `note` it once the return is taken, so that an edit made after that is seen as the user's. `commit_statistics` joins the guard's table.
- [ ] On `AgentsNeeded` the row notes the answered pairs it used and calls `hold` with an empty state and `checklist=None`; on `PromptEdited` it notes the pairs. Both go on.

**Verification:**

- `test_terminal_statistics_row.py`, over the real graph and `plugin/`, a new `TerminalDrive` for each call. The prompt is a literal, the block of `plan_orchestration_instructions_core.md` → `### D.1 Write the first branch-statistics file (pre-user-review)` with its values filled in.
- The file committed with `Ds` ticked; a writer that returns `not_written`, one that fails three times, one that wrote no file, and a refused commit, each narrated and each ending in the tick.
- A user's change before the writer goes out is asked about with no agent started; one made between the return and a commit cut by STOP is asked about at the commit; one that stands is asked about again.
- An interrupted writer's file raises no question, and the writer goes out again.
- An edited prompt raises `PromptEdited` before the writer goes out; an owed return is taken although the prompt was edited.

**Deviations from plan:**

- The question before the walk has one more condition than the plan lists: it is not asked when the saved walk stands at `commit` or `tick`. Typing the command again clears the terminal record, so after a STOP between the return and the commit the drive no longer resumes the row; with the plan's conditions alone the question would be raised by `write`, while the verification wants it at the commit.
- **Assumption:** the new template also carries the reason, `USERS_CHANGES_CAUSE` or `NOT_CHECKED_CAUSE`, besides the file's path, so that one text is true for a user's change and for a check that failed. It is wording only and can be changed in one file.
- A user's edit made while the saved walk waits at `write` and no writer was handed out, after a PAUSE or an edited task prompt, counts as the run's and is not asked about: Task 4's rule reads that saved walk as an interrupted writer's. The module docstring of `host/statistics_run.py` states it; telling the two apart would change `host/closing_files.py`, which is outside this task's targets.
