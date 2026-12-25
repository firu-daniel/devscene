### 2. A user's edit of the flow-progress ledger goes into a task's commit, and the documentation names no such case

**File:** `docs/cli.md` (**A task run typed in a terminal**) — "- **When the run cannot tell your edit from its own.** During the implementation, these edits are treated as the run's:"
**Class:** Wrong behaviour
**Failure:** If a user has an uncommitted edit in `<stateDir>/flow_progress/<branch>_progress.md` while a typed run implements, then the next task's commit holds that edit with no question asked, and the documented list of such cases does not name it.

`TaskFiles` does not judge the flow-progress ledger, the run reports record or the improvement observations file (`devscene-flow-host/src/devscene_flow_host/host/task_files.py` → `_not_judged`). None of the three therefore reaches the `--leave-out` list. `commit-on-branch.sh --unit task` itself leaves out the observations file and the run reports record, but not the ledger, so a changed ledger is staged as an ordinary changed path.

The task prompt requires that a user's change "in any file of the repository, is neither discarded nor committed", and that the documentation "names every other case in which the run cannot tell the two apart". `docs/cli.md` says that an edit of the task prompt is the exception. Its list, the README's **What cannot be told apart.** and the `task_files.py` docstring all leave the run's own records out.

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py` used `_Run` of `tests/test_terminal_loop.py`. It appended a line to the ledger, handed out Task 1, returned `implemented` with `a.txt` changed, and made the next call. Nothing was asked. The commit `feat: Task 1 — one` held `a.txt`, the ledger and the story index, and `HEAD`'s ledger held the user's line. That an edit of the run reports record is committed too was confirmed only by reading `host/engine_run.py` → `_committing_reports`, which commits the record whole through `commit_run_reports`.

**Fix:** name the case. The run writes these records itself and commits them whole, so leaving an edit out of the task's commit would only move it into the commit of `A`.

1. In `docs/cli.md`, add this item to the list, directly before "A headless run that takes over from a session has two more cases":

   ```markdown
     - One made in a record the run keeps, the flow-progress ledger or the run reports record `<stateDir>/run_summaries/<branch>_reports.json`, goes into one of the run's commits, and the run does not ask about it.
   ```

2. In `devscene-flow-host/README.md`, add to the end of the bullet **What cannot be told apart.** under **The user's changes and the files of a task.**: "An edit of the ledger goes into the next commit that takes it, a task's included, and an edit of the run reports record into that record's next commit."

3. In `devscene-flow-host/src/devscene_flow_host/host/task_files.py`, add to the docstring's "What cannot be told apart:" list:

   ```
   - An edit of the flow-progress ledger or of the run reports record, which are not judged: it goes
     into the run's next commit that takes the file, for the ledger a task's commit too.
   ```

4. In `devscene-flow-host/tests/test_terminal_loop.py`, add this case after `test_the_users_files_are_in_no_commit_and_stay_as_they_are`, so the documented case is pinned:

   ```python
   def test_an_edit_of_the_ledger_goes_into_the_tasks_commit(run: _Run) -> None:
       run.write(_LEDGER, run.read(_LEDGER) + "\nA note.\n")
       run.hands_out()
       run.implements(a="agent 1\n")
       assert run.hands_out() == _PROMPT_2
       assert run.committed(_TASK_1) == ["a.txt", _LEDGER, _INDEX]
       assert run.status() == []
   ```

Run the one test file this fix edits: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_terminal_loop.py`.
