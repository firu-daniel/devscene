### 3. Two READMEs say the watcher records analytics after every headless session

**File:** `cli/README.md` and `cli/templates/scripts/README.md` — "which the watcher runs after every headless session to record that session's time, cost and reliability"

The watcher runs `run-analytics.sh` once per launch, after the run driver has exited, and that call records every session the drive started (`cli/templates/scripts/autonomous-watcher.sh` → `record_run_analytics`). "After every headless session" was true of a session the watcher started itself. This branch corrected the same statement in the header of `cli/templates/scripts/run-analytics.sh`, in `cli/templates/state-dir/run_analytics/README.md` and in `docs/watcher.md`, and missed these two. Confirmed by reading.

**Fix:** in both files, replace

```
which the watcher runs after every headless session to record that session's time, cost and reliability,
```

with

```
which the watcher runs after each launch of the run driver ends to record the time, cost and reliability of every session the driver started,
```

Leave the rest of each sentence as it is.
