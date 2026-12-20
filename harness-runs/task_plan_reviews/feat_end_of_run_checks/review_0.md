# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a relaunch the driver answers with `stopped: stop` over a finished ledger is recorded `completed`, its checks never passed**
   Task 2 routes a relaunch over a finished ledger to the driver, but changes nothing in how the watcher classifies a driver stop that is not a park. `host/engine_run.py` → `_drive` returns `stop` for a `<stateDir>/STOP` in the working copy before any row runs, so Task 6's step, which runs only on `NEXT_DONE`, does not run. `autonomous-watcher.sh` → `planning_driver_run` turns every driver exit `3` into `0`. `classify_run_exit` then archives the launch's answered pairs (`launch_answered_set`), finds no top-level question, reads `hr_run_ledger_state` as `finished`, and writes `status completed`. Before this story a finished ledger meant nothing was owed; with checks configured it does not. The prompt requires that once the question is answered "the check runs again, and the run finishes only when it passes".
   **Raised against:** "It decides only which process a relaunch starts."
   **Must hold:** With a check configured in the main checkout, a driver stop other than `stopped: park` over a finished ledger is never recorded `completed`, and the next resume launches the driver again.
   **Class:** Wrong behaviour
   **Failure:** If the watcher relaunches a run whose end-of-run question was answered while `<stateDir>/STOP` is in the working copy, then the driver prints `stopped: stop`, the answered pair is archived, and the run is recorded and notified as `completed` with its check still failing.
   **Fix:** In `task_2_plan.md`, add to the `autonomous-watcher.sh` work that a driver exit `3` whose first line is not `stopped: park`, over a ledger `hr_run_ledger_state` calls `finished`, with `hr_end_of_run_checks_configured "$MAIN_REPO"` returning 0, is classified through the existing `paused` / `unfinished` arm instead of `completed`. Correct the "Where this task stops" paragraph to match. Add a case to `watcher-planning-driver.test.mjs`: `ALL_DONE_LEDGER`, one check configured, an answered end-of-run pair, the driver answering `stopped: stop`; the record is not `completed`, and the following resume calls the driver. Keep the task within five `**Work:**` bullets and 20 points, splitting it if it does not fit.

2. **`task_8_plan.md` — its last verification step cannot pass, because register entry C does not exclude the research directories**
   The pathspec `":!docs/*-research"` in derivation entry C excludes nothing: git matches it against whole file paths. Run verbatim, entry C prints five files the register does not list (they are under `## Should Fix` 1). Task 8 tells the implementer to run that entry and find no unlisted site. With `":!docs/*-research/*"` the same command prints only `.claude/context/conventions.md`, `devscene-flow-host/README.md`, `docs/watcher.md` and `plugin/instructions/prompt_injection_screen.md`, each of which has a row.
   **Raised against:** "The story index's `## Scope register` derivation entries B and C, run again, reach no site that the register does not list."
   **Must hold:** Every derivation entry Task 8 tells the implementer to run reaches only sites that are rows of the register.
   **Class:** Wrong action from operative text
   **Failure:** If the implementer runs derivation entry C as Task 8's last `**Verification:**` bullet says, then it prints files under `docs/run-phases-graph-research/` and `docs/run-state-record-research/` that no row lists, and the verification fails.
   **Fix:** In the story index (`feat_end_of_run_checks_story_plan.md`), change entry C's pathspec to `":!docs/*-research/*"` and state that the research directories are left out because they are dated records. Task 8's bullet then holds as written.

## Should Fix
1. **Story index, `## Scope register` — sites entry C reaches that are not rows.** None needs a change, since each is a dated research record: `docs/run-phases-graph-research/03-commit-push-tick.md`, `docs/run-phases-graph-research/reviews/03-commit-push-tick.md`, `docs/run-state-record-research/README.md`, `docs/run-state-record-research/reviews/01-state-inventory.md`, `docs/run-state-record-research/reviews/README.md`. The pathspec correction in Must Fix 2 resolves this too.
2. **`task_6_plan.md` — the fixture ignores none of the files the harness ignores.** `observed_run.py` plants no `.gitignore`, so `harness-runs/.flow_walker_state/` and `harness-runs/clarifications/` count as committable there. A park question quoting the check's output holds the home path, so the planted check would keep failing on the question itself, and the step's own record file would be committed as a fix. Say that a run with checks configured also plants the ignore rules `init` writes for those two directories.
3. **`task_5_plan.md` — which workflow files are put back is ambiguous.** "put such a path back to its bytes at `HEAD`" can be read as every changed file under `.github/workflows/`, including one already uncommitted before the fix. Limit it to the fix's files, the paths whose fingerprint differs from the record's.

## Nice to Have
1. **`task_4_plan.md`, `task_5_plan.md`, `task_6_plan.md`** — `run_script` and `run_end_of_run_step` are coroutines (the first handles `asyncio.CancelledError`), but their signatures are written without `async` on both sides.
