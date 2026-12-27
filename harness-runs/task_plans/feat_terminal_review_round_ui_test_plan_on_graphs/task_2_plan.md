### Task 2 — Run the UI-test plan update in a typed round

**Goal:** `run_ui_test_plan_row` drives the `user_review_ui_test_plan` graph in a terminal: it stops for the writer, a later call goes on with what the writer returned, and prompt, commits and questions are a headless drive's.

**Depends on:** Task 1:

- `users_plan_changes(repo_root, state_dir, branch, number) -> tuple[str, ...]` in `host/open_ui_test_update.py`: the plan files whose uncommitted changes are the user's.
- `UiTestPlanExecutor(…, hand_out=WriterHandOut(owed, users_files))` in `host/ui_test_plan_dispatch.py`, with `WriterHandOut` imported from its owner, `host/fix_plan_dispatch.py`: `owed: Callable[[], bool]`, `users_files: Callable[[], Sequence[str]]`. While `owed()` is true it only takes the return. Otherwise it calls `users_files()` before it touches a file: a non-empty answer raises that module's `UsersFilesInTheWay`, whose `paths` names the files, and an exception from the callable propagates.

**What needs no saved state.** The answered pairs are read from disk in each call, and a writer's questions are committed and asked in the call that takes its return. So the row's state between two calls is `{}`.

**What needs no guard.** `commit_ui_test_update` compares the files with the record and answers `redo` when they differ, so it never commits an edit made after the return. The hand-out's `users_files()` then finds that edit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_templates/users_files.md` (new)
- `devscene-flow-host/tests/test_terminal_ui_test_plan.py` (new)

**Work:**

- [ ] `run_ui_test_plan_row(request, *, worked_in_this_drive, round_number: int | None = None)`. With a number the row is that round's, in the graph's binding, the parks, the pairs and the record. It is required with `request.terminal`; without it the active round is taken. With no `terminal`, the entry, executor, sessions, signals, counter, exits and consumed pairs stay as they are.
- [ ] With a `terminal`, as `host/single_row.py` → `run_single_row` does it: `TerminalExecutor` in place of `ClaudeExecutor`, inside `UiTestPlanExecutor`; `terminal.wrap` outside the row's whole executor; `TerminalSessions`, with `request.run_reports`; limits, signals and counter through the drive. A saved `Dispatch` is continued when the drive `resumes` the flow. No agent flag, MCP file or session environment is built.
- [ ] The hand-out's `users_files`: first `host/screened_prompt.py` → `require_screened_fixes` with the round, which raises `PromptEdited`; then it returns what `users_plan_changes` answers, and `UiTestPlanExecutor` raises `UsersFilesInTheWay` over a non-empty one. `owed` is `terminal.owed_return` of the writer's node being there.
- [ ] `UsersFilesInTheWay` ends the row as one `park`, raised by `COMMIT_UPDATE_NODE`, its body opening with `UI_TEST_PLAN_PARK_LINE` of the round and then `users_files.md`: which files, that no writer was started, and to commit them or move away one that no commit holds, then answer. That node is a function's, so the answer reaches no writer, and the next call looks at the files again.
- [ ] `AgentsNeeded` gives `note_consumed` what `_consumed` answers, then calls `hold` with `{}` and goes on. Any other exception gives the same and goes on. Update the module docstring.

**Deviations from plan:**

- `host/ui_test_plan_exits.py`, which is no target, changed too: its private template renderer `_rendered` is now the public `ui_test_plan_text`, so the new question uses it instead of a second reader of `ui_test_plan_templates/`.
- **Assumption:** `run_ui_test_plan_row` with a `terminal` and no `round_number` is a `ValueError` worded `NO_ROUND_NUMBER`. The plan says the number is required and names no error; the wording is one constant.

**Verification:**

- `test_terminal_ui_test_plan.py`, over the real graph, the real `commit-on-branch.sh` and a planted repository, opening with the rule it enforces: a changed plan, committed and pushed with `RU` ticked; a first plan; nothing to add; `no_ui`; questions, whose answer the next prompt carries; a blocker; an unusable return tried again; a refused commit, made again with no writer.
- A plan file the user changed before the writer goes out is asked about, with its bytes kept and no record written. The same after a refused commit.
- STOP while the writer is out: the return is taken, nothing is committed, and the next `run` commits it with no writer. PAUSE: the update is committed first.
- A task prompt edited before the hand-out is `PromptEdited`, and no file changes. A newer review file changes neither the round nor the prompt.
