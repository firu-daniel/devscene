# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_1_plan.md` — the failed-append case counts one log line where the Work produces two.** The Work says *"A failed append is one `log` line naming the branch and the file"*, and one launch appends twice (`start`, then `stop`). With the intervals path made a directory both appends fail, so the watcher log gains two lines. The Verification bullet says *"one watcher-log line names the failure"*. State one line per failed event, two for the launch.
- **`task_1_plan.md` — *"It writes nothing to stdout"* does not hold on the failure arm.** The watcher's `log` helper (`autonomous-watcher.sh` → `log()`) pipes through `tee -a "$WATCHER_LOG"`, so the failure line also reaches stdout. Say that the function writes nothing to stdout of its own beyond that `log` line.
- **`task_4_plan.md` — two header statements in `run-analytics-report.jq` are not named for update.** The roll-up text lists the fields `branch-status` reads as *"fixed names"*, and Task 6 makes it read `no_session_ms`. The `Mode markdown` text lists what `## Whole run` shows as *"the run's Wall, Active, Host-suspended and Idle"*, and this task adds a `No session open` row. Add both to the header bullet.

## Nice to Have

- **`task_4_plan.md` — `cli/templates/state-dir/run_analytics/README.md` says the files are committed *"after every headless session"*.** A launch that ran no session now commits its interval too. Task 7 corrects the matching statement in `docs/watcher.md`; the README could take the same words.
