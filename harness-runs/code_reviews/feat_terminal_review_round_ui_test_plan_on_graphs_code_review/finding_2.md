### 2. Three questions of the update tell a terminal user that an uncommitted plan edit is removed or dropped, but a typed round asks about it

**File:** `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_templates/` — three templates:

- `not_done.md` — "parks the round again at its next start, and an uncommitted new file is removed."
- `questions.md` — the same sentence
- `plan_changed.md` — "2. Commit any edit you want to keep: an uncommitted one is dropped."

These templates were written for a headless round. This branch now shows them in a terminal too, where they describe the wrong behaviour. Before a typed round starts the writer, `host/ui_test_plan_run.py` (`_hand_out`) asks `users_plan_changes` for the user's plan files, and `UsersFilesInTheWay` turns any it finds into a question:

- After a blocker or a failed writer the record of the update is cleared, so every changed plan file counts as the user's. A new file is asked about, not removed.
- After the writer's questions the same holds, or the record still has what the writer left, and a file that differs from it is asked about.
- After the plan-changed stop the record still has what the writer left, so a file the user edited is asked about, not dropped.

`docs/cli.md` §5, **Your own changes while the UI-test plan is updated.**, describes the typed behaviour correctly, so the question on screen and the documentation disagree. The step the questions give, to commit or revert first, still works on both routes. This was confirmed by reading the code and the existing cases in `test_terminal_ui_test_plan.py`, not by a run.

**Fix:** state both routes in the shared templates. Both routes must keep the same question text, because `test_terminal_ui_test_plan_agreement.py` compares them, so do not add a second set of templates. Behaviour does not change on either route.

1. In `not_done.md` and `questions.md`, replace the line that opens "Commit or revert any edit" with this one line:

   ```
   Commit or revert any edit you make to the UI-test plan before you answer. A headless run parks the round again over an uncommitted change to a plan file already committed, and removes an uncommitted new file. A round typed in a terminal asks about either.
   ```

2. In `plan_changed.md`, replace item 2 with:

   ```
   2. Commit any edit you want to keep. A headless run drops an uncommitted one, and a round typed in a terminal asks about it.
   ```

3. Update the literals that hold the old text:
   - `devscene-flow-host/tests/test_ui_test_plan_exits.py` — the two literals with "uncommitted new file is removed." and the one with "an uncommitted one is dropped."
   - `devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py` — the end of `_BLOCKED_ASKS`, "uncommitted new file is removed."

Leave `host/fix_plan_templates/not_done.md` alone: its similar sentence belongs to the fix planning.
