# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_7_plan.md` — a docs root that holds the state directory.** `put_back_docs_step` returns every modified tracked file under `docs.root` to `HEAD`, and `unfinished_docs_paths` hides all of them from the working tree check. The schema allows a `stateDir` under `docs.root` (`docs/devscene` in `docs`). There the put-back also reverts the drive's own improvement observations file, and the check hides every state file. `host/fix_item_entry.py` → `restore_fix_files` already keeps the observations file and the run reports record. Leave out state-directory files other than the list, the register and the review folder, and add a case.
- **`task_7_plan.md` — the spelling of `docs.root`.** `records/config.py` → `_docs_root` strips only a trailing `/`, and the schema sets no pattern for the key. `./docs` works for the docs phase itself, since `in_docs_root` compares `PurePosixPath` values, but it gives the prefix `./docs/`, which matches no path `modified_tracked_files` returns. The task mentions normalising only for `.`. Say that the folder is normalised for every value, and add a `./docs` case.
- **`task_14_plan.md` / `task_17_plan.md` — a stop between two documents.** Task 17 asks for "STOP between two documents", and Task 14 says Tasks 15 to 17 add no helper to `ReviewDocsRun`. Its wrapper can refuse a commit or kill the driver at one, but cannot leave the `STOP` file as a commit lands. A `STOP` left by an agent's session lands inside a document. `docs_drive_run.py` → `on_commit` has this action, `stop`. Add it to the wrapper in Task 14 and to Task 17's **Depends on:**, which could also name the inherited `killed_drive` with `Cut` for the kill while a writer has a document half written.
- **`task_9_plan.md` — "Starting at `check` repeats no work" is not true.** After a writer's `error` route the record stays at step `open` and the saved call is at `close`. Restarted at `check`, `next` dispatches the writer again. A failed review saved at `save` is made again, and so is a failed survey saved at `tick`. State this as the accepted cost, so Tasks 18 and 22 do not record the false reason.
- **Story index, `## Scope register` — a site no derivation entry reaches.** `docs/remote-execution.md` → *"an engine session takes over only at an open entry the driver does not run"* becomes false, since the driver now runs `R5d` and may still leave it open. The same paragraph says where the driver stops for the job's remaining time in the earlier steps, and has no sentence for the docs phase. Task 21 edits only **The walker state.** in that file. Corrected D2, strictly wider, with a row for the site owned by Task 21:

  ```
  git grep -n -o -i -E "round's docs (entry|phase|row)|in a hands-on-review round|three cases the|no docs entry|run_docs_survey_row|DocsSurveyFunctions|unfinished_digest_paths|DOCS_SURVEY_FUNCTIONS|tick_docs_survey|open entry the driver does not run" -- "*.md" "schemas/*.json" ":!harness-runs/*/feat*" ":!harness-runs/*/fix*" ":!harness-runs/*/chore*" ":!harness-runs/*/refactor*" ":!examples"
  ```
- **`task_2_plan.md` — a second comment in `cli/src/config/model.ts`.** The doc comment of `scriptDrivenPlanningEnabled` says that an open docs entry stays the engine session's, which this branch makes false. The task names only the comment of the `scriptDrivenPlanning` field.
- **`task_11_plan.md` — `commands/run_driver.py` is in no task's targets.** Its module docstring lists every row's narration prefix, `[roundstats-drive] ` among them, and needs `[rounddocs-drive] ` for the round's docs row.

## Nice to Have
- **`task_5_plan.md`** — the verification grep says `DOCS_ENTRY` is found only as the default of `entry`. It also finds the import line.
- **`task_21_plan.md`** — in `docs/watcher.md`, step 1 gives the branch-statistics file's window as *"with `RG` ticked and `R5s` open"*. After Task 13 that window also needs `R5d` resolved. The task adds the docs step's window but does not say to narrow this one.
