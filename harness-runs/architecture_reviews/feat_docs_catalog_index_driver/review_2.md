# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_5_plan.md` and `task_15_plan.md` still describe Task 1's earlier classification rule** — `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` (*"Contract before consumer, always"*). Both tasks write consumers of `classify_run_exit`'s outcome and log text, and neither carries the new `stopped: unfinished` arm:
   - `task_15_plan.md`, fourth background bullet: *"With none, or on a run an engine session finished, a finished checklist is `completed`."* After `stopped: unfinished` it is now `paused` / `unfinished`, with or without a check configured, so `docs/watcher.md` would state the old rule. Add that exception to the bullet.
   - `task_5_plan.md`, **What is true now.**: *"After a driver stop over a finished checklist with a check configured … the watcher's log line carries `the end-of-run checks are still owed`"*. After `stopped: unfinished` the line carries `although the checklist on disk reads as finished` instead. The `branch-status.md` bullet would then fall to its existing "Otherwise" case, which names the first `[ ]` entry although the checklist on disk shows none. State the exception, and have the bullet say for that line that the next launch opens the uncommitted box again and that the run log names the cause.
