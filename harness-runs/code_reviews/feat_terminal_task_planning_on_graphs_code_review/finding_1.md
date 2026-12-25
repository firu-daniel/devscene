### 1. "Move them away" cannot work for a plan file a commit already holds, so the run asks the same question again

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_files.py` (`USERS_FILES_CAUSE`) — "Commit them or move them away, then answer."
**Class:** Wrong action from operative text
**Failure:** If a user moves away a changed plan file that `HEAD` holds, as `USERS_FILES_CAUSE` tells them to, and answers, then `GuardedPlanningFunctions` refuses the same commit again and the run asks the same question.

When a planning commit would hold a file the user changed, the guard refuses it and the run asks the question built from `USERS_FILES_CAUSE`. The text offers two ways out: commit the files, or move them away.

Moving away works only for a file no commit holds yet. From the first round's commit on, the story index, the task files and the review files are all in `HEAD`. A moved file is then a deletion: `uncommitted_changes` lists it as `absent`, the record's `users` still names it, and `_judged` counts it as the user's again. Undoing the edit does not help either, because a file in `users` stays the user's whatever it holds.

A probe planted a committed story index, a writer's uncommitted revision of it and then a user's edit, and asked `users_planning_files` for `plan-round` after each step:

- edited: the story index is named;
- moved away: still named;
- the user's edit undone, back to the writer's text: still named;
- committed: nothing is named.

That the refused commit is then asked about again was confirmed by reading `_ask` in `host/run_exits.py` and the graph's `error` edges, not by a run.

The suite does not show this. `_moves_it_away` in `devscene-flow-host/tests/test_terminal_task_users_changes.py` also runs `git checkout -- <file>` for a file `HEAD` holds, a step the text never mentions. That step is not a good remedy to print: it drops the writer's uncommitted revision of the same file from the round's commit.

**Fix:**

1. In `planning_files.py`, replace the constant:

   ```python
   USERS_FILES_CAUSE: Final = (
       "you have uncommitted changes in files this run would commit: {paths}. "
       "Commit them, then answer. A file that no commit holds yet can be moved away instead."
   )
   ```

2. Update the three literals that repeat the old text: `_refused` in `devscene-flow-host/tests/test_planning_files.py`, `_GUARD_TEXT` in `devscene-flow-host/tests/test_terminal_planning.py` and `_ASKED` in `devscene-flow-host/tests/test_terminal_task_users_changes.py`. Leave the same sentence in `host/catalog_run.py` and its tests alone: it belongs to the docs catalog run.

3. In `devscene-flow-host/tests/test_planning_files.py`, add one case that holds the reason for the new text. Commit `_STORY`, hand out `plan_writer`, write the writer's revision, and vouch with the gates out and `plan_writer` taken. Then write the user's text, vouch again, and assert `run.users(run.start())` is `(_STORY,)` after the file was renamed to a path outside the planning folders, and `()` after the user's text was put back and committed.

4. In `devscene-flow-host/README.md`, under **The user's changes to the plan files.** → **What follows.**, replace "and the run asks for the file to be committed or moved away" with "and the run asks for the file to be committed, or moved away when no commit holds it yet".

5. In `docs/cli.md`, under **A task run typed in a terminal.** → **Your own changes.**, replace "it asks you to commit the file or move it away first" with "it asks you to commit the file first; a file that no commit holds yet can be moved away instead". Leave the docs catalog run's own **Your own changes.** item as it is.
