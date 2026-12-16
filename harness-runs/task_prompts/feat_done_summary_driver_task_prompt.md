## Goal

Make the run driver finish a task run itself: run the completion check, write the run summary file, and commit it together with the run-complete ledger entry ticked, so the watcher launches no engine session after the driver.

Today the driver hands off at the run-complete entry, and the watcher starts an engine session only to check the ledger, flip that entry, and write and commit the summary in separate commits.

Also fix the observations step so that, after its commit is refused, the refused version of the observations file is no longer left staged, as the clarification digest step and the run reports record already do.

## Decided

- 2026-12-15: the summary file is written by a script, never an agent, and is the same file the engine session writes when the driver is not in use.
- 2026-12-15: a corpus-staleness entry repeated once per plan round and per reviewer is accepted, not de-duplicated.
- 2026-12-16: the summary and the run-complete tick land in one commit. Writing or committing the summary is best-effort: a failure is logged and the entry is still ticked, never parked; only a failed completion check leaves it open.
- 2026-12-16: the watcher's completed notification, `/devscene:branch-status` and a remote job's completed comment showing the summary are a later branch (`feat_run_summary_status`).
- 2026-12-16: since `feat_run_reports_row_commit`, the driver commits the run reports record after every row; a refused commit of a record already on the branch loses that row's reports by design.

## Not this branch's work

- The engine session's run-complete step when script-driven planning is off: unchanged.
- The docs phase on the driver: a repository with docs on still hands off at the docs entry.
- The user-review engine's closing steps.

## Done when

- A task run with script-driven planning on ends at the driver with the run-complete entry ticked and the summary file in the same commit, and the watcher launches no engine session.
- A run whose ledger has an open entry before run-complete, or whose recorded phase settings differ from the live ones, leaves run-complete open and parks or stops as the completion check says, writing no summary.
- A summary write that fails, or a summary commit that is refused, still ticks run-complete and is logged.
- After a refused observations commit, the index holds the committed version of the observations file.

