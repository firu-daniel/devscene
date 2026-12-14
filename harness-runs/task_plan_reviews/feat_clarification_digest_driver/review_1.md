# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_10_plan.md` — a commit resumed after a reset can tick `Dc` with the new blocks gone and nothing logged**
   The `commit_clarification_digest` bullet states one commit call and no check of what is on disk. A saved `Call` at `commit` is continued without running `write` again (`host/single_row.py`), and the stall watchdog resets tracked files to the last commit before it relaunches (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_reset_var`). When the digest was already tracked, the new blocks are gone at that point, and the commit lands with the ledger tick alone, as `committed`. An untracked first digest is not affected by that reset. The case is narrow: it needs a digest already committed on the branch while `Dc` is open, and a stall during the commit. `host/statistics_step.py` → `StatisticsFunctions._commit`, which the task names as its model, checks for its file first. The task could have the commit function confirm that the digest on disk still differs from `HEAD`, or log a cause when it does not.

2. **`task_13_plan.md` — the temporary-root case depends on the host**
   The **Hostile text and paths** bullet asks that text naming "the temporary root" leaves none of it in any commit. `scrub_absolute_paths` leaves a one-segment path alone. Where `tempfile.gettempdir()` is `/tmp`, a case quoting the bare root would fail, although it passes on macOS. The task could say to quote a path of two or more segments under the root.
