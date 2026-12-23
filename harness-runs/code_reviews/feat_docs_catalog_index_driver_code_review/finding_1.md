### 1. `/devscene:branch-status` names a `[ ]` entry that does not exist after a driver's `stopped: unfinished` over a finished checklist

**File:** `plugin/commands/branch-status.md` (the `pause_reason` `unfinished` bullet) — "read the log lines below first, then say one of three things"

This branch gave `classify_run_exit` a new outcome (`cli/templates/scripts/autonomous-watcher.sh`, `driver_tick_unproven`): a docs run whose driver answered `stopped: unfinished` while the checklist on disk reads as finished is `paused` / `unfinished`, with this `watcher.log` line:

```
run '<branch>' paused (unfinished) — the run driver answered 'stopped: unfinished' although the checklist on disk reads as finished; the run log names the cause; resume with /devscene:branch-resume <branch>
```

The bullet has no case for it. The line contains neither `the end-of-run checks are still owed` nor a preceding `not classifying it completed`, so the command falls to its last "Otherwise". It then tells the user that the session ended before its ledger finished and that the resume continues at the checklist's first `[ ]` entry. No session ran, and the checklist on disk has no `[ ]` entry. The resume it names still works, so this is a wrong statement and not a wrong step. Round 2 of the plan's architecture review raised the same gap against Task 5, and the implementation does not cover it.

**Fix:** in that bullet, make two edits and change nothing else.

1. Replace `then say one of three things.` with `then say one of four things.`
2. Directly after the sentence ending `and that the resume runs the end-of-run checks.`, insert:

```
Otherwise, when that same newest line contains `although the checklist on disk reads as finished`, say the run driver ended unfinished with every box ticked on disk, so there is no `[ ]` entry to name, that the run log names the cause, and that the resume opens again any box no commit holds and goes on from there.
```

The quoted literal must match `classify_run_exit`'s `cause` byte for byte. Check it with `git grep -n "although the checklist on disk reads as finished" -- plugin cli/templates`, which must print one line from each tree.
