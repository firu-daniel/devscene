# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_14_plan.md` — the shared planted run cannot refuse the commits `task_16_plan.md` needs refused**
   Task 14 gives `ReviewDocsRun` one way to refuse a commit: the first `n` of a kind. It says Tasks 15, 16 and 17 add no helper, so what they need must be listed there. Task 16 restates the same contract, then asks for two cases it cannot produce:
   - *"Every commit of the list after the first is refused, so a closed target's mark never lands"* needs the first `docs-targets` commit to land and later ones to be refused. Refusing the first `n` refuses the survey's own list commit, which ends the docs phase at `tick` with no section and no target. A later `docs-document` commit also carries the list, so it must be refused too.
   - *"a review leaves the register modified while every docs commit is refused"* needs a review to run. With every docs commit refused from the first one and no section of the round's own at `HEAD`, the phase never reaches a document.

   The task run's suite already has the needed shape: `devscene-flow-host/tests/docs_drive_run.py` → `on_commit(kind, nth, action)`. Task 14 also lists only *"earlier sections of the list"* as plantable, while Task 15 needs the round's own section committed before the drive.
   **Raised against:** "It can refuse the first `n` commits of a kind, and kill the driver at a commit before or after it landed."
   **Must hold:** `task_14_plan.md` defines a refusal helper that can let the first commits of a kind land and refuse the later ones, and a way to plant the round's own section already committed; `task_16_plan.md` restates that same contract, and each of its cases can be produced with it.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 16 writes the case "Every commit of the list after the first is refused" with the helper Task 14 defines, then the survey's own list commit is refused, no target is ever listed or closed, and the case cannot be made to pass without the helper Task 14 forbids adding.
   **Fix:** In `task_14_plan.md`, second Work bullet, replace the first-`n` refusal with one that takes the kind and which of its commits to refuse, including "from the k-th on", in the form of `docs_drive_run.py` → `on_commit`. In its first Work bullet, let the arguments also plant round 2's own section. In `task_16_plan.md`, restate that contract under **Depends on:**. In the fourth Work bullet, say that every later commit carrying the list is refused, `docs-document` ones included. In the fifth, say that the round's own section is planted, or that the first list commit lands.

## Should Fix
1. **`task_7_plan.md` — a docs root that holds the state directory.** `put_back_docs_step` returns every modified tracked file under `docs.root` to `HEAD`, and `unfinished_docs_paths` hides all of them from the working tree check. The schema allows `stateDir` under `docs.root` (`docs/devscene` in `docs`). There the put-back also reverts the drive's own improvement observations file, and the check hides every state file. `host/fix_item_entry.py` → `restore_fix_files` already leaves out the observations file and the run reports record. Do the same here, leave out state-directory files other than the list, the register and the review folder, and add a case.
2. **`task_7_plan.md` — the spelling of `docs.root`.** `records/config.py` strips only a trailing `/`, so `./docs` gives the prefix `./docs/`, which matches no path `modified_tracked_files` returns. The next launch would park on the half-written document. Say that the folder is normalised for every value, not only for `.`.
3. **`task_9_plan.md` — "Starting at `check` repeats no work" is not true.** After a writer's `error` route, the record stays at step `open` with its cause and the saved call is at `close`. Restarted at `check`, `next` dispatches the writer again. A failed review saved at `save` is reviewed again, and a failed survey saved at `tick` is made again. State this as the accepted cost, so Tasks 18 and 22 do not record the false reason.
4. **Story index, `## Scope register` — a site no derivation entry reaches.** `docs/remote-execution.md` → *"A job takes script-driven planning on the same terms as a local run"* says an engine session takes over *"only at an open entry the driver does not run"*. That stops being true, since the driver now runs `R5d`. The same paragraph says where the driver stops for the job's remaining time in each step, and has no sentence for the docs phase. Task 21 edits only **The walker state.** in that file. Corrected D2, strictly wider, with a row for the site owned by Task 21:

   ```
   git grep -n -o -i -E "round's docs (entry|phase|row)|in a hands-on-review round|three cases the|no docs entry|run_docs_survey_row|DocsSurveyFunctions|unfinished_digest_paths|DOCS_SURVEY_FUNCTIONS|tick_docs_survey|open entry the driver does not run" -- "*.md" "schemas/*.json" ":!harness-runs/*/feat*" ":!harness-runs/*/fix*" ":!harness-runs/*/chore*" ":!harness-runs/*/refactor*" ":!examples"
   ```
5. **`task_2_plan.md` — a second comment in `cli/src/config/model.ts`.** The doc comment of `scriptDrivenPlanningEnabled` says *"An open docs entry stays the engine session's"*, which this branch makes false. The task names only the comment of the `scriptDrivenPlanning` field.
6. **`task_11_plan.md` — `commands/run_driver.py` is in no task's targets.** Its module docstring lists every row's narration prefix, `[roundstats-drive] ` among them, and needs `[rounddocs-drive] ` for the round's docs row.

## Nice to Have
1. **`task_5_plan.md`** — the verification grep says `DOCS_ENTRY` is found only as the default of `entry`. It also finds the import line.
