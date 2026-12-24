### 3. The watcher still says a park holds only answered escalations for an uncommitted unit

**File:** `cli/templates/scripts/autonomous-watcher.sh`, at the five sites below, and its self-adopted copy `scripts/autonomous-watcher.sh`; and `cli/test/watcher-planning-driver.test.mjs` (`HELD_1`) — "holding answered escalation(s) for their unit's re-run: 1"

**Problem.** On a park at a held push, `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_park_at_held_push` puts every answered question the drive did not use on the `held:` line, on every engine, a docs catalog run included. The branch updated `docs/watcher.md` and the flow host's README for that. The watcher's header, comments and log line still describe `held:` as escalations waiting for a unit that has not committed.

An operator reading `watcher.log` after such a park sees `holding answered escalation(s) for their unit's re-run`, which is not what was held. The indices are handled correctly, and the text gives no step to follow, so this is a Should Fix.

**Fix.** In `cli/templates/scripts/autonomous-watcher.sh`:

1. Header, `THE SEQUENCE` — "names — escalations it holds for a unit that has not committed — so they stay at the top level for that unit's re-run (hold_driver_held)". Reword to: "names — answered questions the drive did not use, which a later drive reads — so they stay at the top level (hold_driver_held)".
2. Header, `THE DRIVER'S ARGV` — "`stopped: park` only and only when it holds answered escalations for a unit that has not committed, a line `held:`". Reword to: "`stopped: park` only and only when it holds answered questions for a later drive, a line `held:`".
3. The comment above `hold_driver_held` — "Drop each answered pair a driver park reported holding for a unit that has not committed from the record's consumed set, and archive none of them, so classify_run_exit's union archive leaves them at the top level for that unit's re-run on the next drive". Replace "for a unit that has not committed" with "for a later drive", and "for that unit's re-run on the next drive" with "for the step that reads them".
4. `classify_run_exit` — "less the escalations a driver park held for their unit, which" becomes "less the pairs a driver park held for a later drive, which"; and "or it is an escalation a driver park held for its unit's re-run, and that exit is a park anyway" becomes "or it is a pair a driver park held for a later drive, and that exit is a park anyway".
5. `planning_driver_run`, the log line:

   ```bash
   log "planning driver parked '$branch' holding answered pair(s) for a later drive: $held"
   ```

Re-wrap the edited comments to the surrounding width. Copy the file byte for byte to `scripts/autonomous-watcher.sh`.

In `cli/test/watcher-planning-driver.test.mjs`, change `HELD_1` to match:

```js
const HELD_1 = `planning driver parked '${BRANCH}' holding answered pair(s) for a later drive: 1`;
```

and in that file's header change "leaves at the top level, for their unit's re-run, the pairs an optional `held:` line names" to "leaves at the top level, for a later drive, the pairs an optional `held:` line names". No other tracked file under `cli/`, `docs/`, `plugin/` or `scripts/` quotes the log line.

**Deviations from plan:** The comment above `classify_run_exit` ("less the escalations a driver park held for their unit (hold_driver_held)") carried the same stale description and is not among the listed sites; it was reworded to "less the pairs a driver park held for a later drive (hold_driver_held)".
