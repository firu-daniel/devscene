### 4. The watcher says a user-review round is "driving its planning"

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_run`) — "driving its planning with" and "three consecutive planning dispatches undelivered"; and its self-adopted copy `scripts/autonomous-watcher.sh`, which is byte-identical

`planning_driver_run` now runs for the `user_review` engine too, and there the driver never plans: it does the round's start only. Two messages still say otherwise:

- the `watcher.log` line `planning driver: '<branch>' driving its planning with <root>`;
- the `paused` notification's cause on `stopped: undelivered`, `paused itself on API overload: three consecutive planning dispatches undelivered — `. In a round the undelivered dispatches are the prompt-injection screen's, so the one message a person gets names the wrong work.

Neither gives a step to follow, so nothing fails. Confirmed by reading both lines; no round was driven to that stop.

**Fix:** name the work by engine, keeping the task engine's text byte for byte. In `planning_driver_run`, after `PLANNING_DRIVER_STOP_KIND=""`, add:

```bash
  local drive_work="planning"
  if [ "$engine" = "user_review" ]; then drive_work="round start"; fi
```

Then change the two messages:

```bash
  log "planning driver: '$branch' driving its $drive_work with $PLANNING_DRIVER_PLUGIN_ROOT"
```

```bash
          PLANNING_DRIVER_PAUSE_DETAIL="paused itself on API overload: three consecutive $drive_work dispatches undelivered — "
```

Make the same edit in `scripts/autonomous-watcher.sh`, so the two copies stay identical.

Add one case to `cli/test/watcher-planning-driver.test.mjs`, beside the other round cases. It repeats *"the driver stops undelivered: the run pauses and its one paused notification names the overload"* over `pilotFixture(t, ROUND)`, and expects the one `paused` notification's detail to start with `paused itself on API overload: three consecutive round start dispatches undelivered — `. The existing task case stays unchanged and must still pass. That test file is the one this fix edits, so it is the only test the fix runs.
