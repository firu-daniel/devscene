### Task 2 — Relaunch the run driver over a finished ledger when checks are configured

**Goal:** When a run's ledger is complete and the main checkout configures at least one end-of-run check, make the watcher launch the run driver, not an engine session, and never record the run `completed` when the driver stopped before the checks passed.

**Why it is needed.** The driver runs the checks after the ledger's last entry, `D`, is ticked. If the drive is stopped between that tick and the end of the checks, the next launch finds every entry resolved. `planning_driver_ready` then answers "off", an engine session starts, finds nothing to do, and the run is classified `completed` with its checks never run.

The launch alone is not enough. A driver that finds `<stateDir>/STOP` or the kill switch stops before any row, with exit `3` and no question or `PAUSE_ACK`. `planning_driver_run` returns 0 for that exit, and `classify_run_exit` reads the finished ledger as `completed`.

**Where this task stops.** It decides which process a relaunch starts, and how the watcher records a driver stop over a finished ledger. Running the checks is the driver's work (Tasks 5 and 6). What this task relies on from the driver is its existing contract, which does not change:

- exit `0` with `consumed:` and `next: done` when the run is finished;
- exit `3` with `stopped: park` and a `question_<n>.md` on disk when it parked;
- exit `3` with `stopped: <kind>` for every other clean stop. `pause`, `budget` and `undelivered` leave a `PAUSE_ACK`, which the watcher already records as `paused`; `stop` and `kill-switch` leave neither a question nor a `PAUSE_ACK`.

A park of this step is raised with the existing ` (script-driven planning)` suffix, so `planning_driver_answered_park` already relaunches the driver on its answer.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/src/config/model.ts`
- `cli/test/plugin-runtime-root-lib.test.mjs`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `harness-run-lib.sh`: add `hr_end_of_run_checks_configured <root>`, which prints nothing.
  - It returns 0 when `endOfRunChecks` holds anything but nothing, 1 when the key is absent, `null` or `[]`, and 2 when the configuration cannot be resolved.
  - A malformed value, such as a string, returns 0: the driver then parks on it instead of the run finishing unchecked.
  - Read it through `hr_config_load`'s one `jq` program as a computed flag, as `protectedBranches.present` is, so no second `jq` runs. Keep the jq 1.5 and bash 3.2 floors.
  - Its comment states that callers pass the main checkout, never a run copy.
- [ ] `autonomous-watcher.sh` → `planning_driver_ready`: in the last test, the one that finds nothing pending, also treat the launch as ready when `hr_end_of_run_checks_configured "$MAIN_REPO"` returns 0. Leave `PLANNING_DRIVER_OFF_REASON` byte for byte as it is. Add the new condition to the header's `READY only when` paragraph.
- [ ] `autonomous-watcher.sh`, the classification of a driver stop:
  - In `planning_driver_run`, set `PLANNING_DRIVER_STOP_KIND` to the kind on the first line of every exit `3`. It is set only for `budget` today, and `budget` keeps its value and its effect.
  - In `classify_run_exit`'s zero-exit arm, after the ledger is read, treat a `finished` ledger as `unfinished` when `PLANNING_DRIVER_STOP_KIND` is set to anything but `park` and `hr_end_of_run_checks_configured "$MAIN_REPO"` returns 0. Set `ledger_detail` to say that the end-of-run checks are still owed and which stop the driver answered.
  - The existing `unfinished` arm then records it, unchanged: `paused` with `pause_reason` `unfinished`, or a pending pause's own reason in job mode. Add no other status or reason.
  - With no check configured, or after `next: done`, the classification is today's. Update the comments of both functions to match.
- [ ] `model.ts`: replace the doc comment on `endOfRunChecks?` with one line saying: end-of-run checks, each with its fix script; a run the run driver finishes applies them after its other steps, from the main checkout's scripts, which the generated permission profile protects; absent means none.
- [ ] Tests. In `plugin-runtime-root-lib.test.mjs`, beside the `hr_script_driven_planning` cases, cover an absent key, `null`, `[]`, one entry, a string value and an unreadable configuration. In `watcher-planning-driver.test.mjs`, give `pilotFixture` an option that configures one check, then add these cases over `ALL_DONE_LEDGER`:
  - No answered pair, the driver answers `next: done`: the only call is `uv`, no engine session starts, and the record is `completed`.
  - No answered pair, the driver answers `stopped: park` and leaves a question: no engine session starts and the record is `parked`, not `completed`.
  - No answered pair, `endOfRunChecks` is `[]`: the launch is today's, one engine session and the unchanged off reason.
  - A `parked` record with an answered pair raised by `end-of-run-checks (script-driven planning)`, and the driver answers `stopped: stop`: the pair is archived, the record is `paused` with `pause_reason` `unfinished`, and no `completed` notification is sent. On the next resume, with the driver answering `next: done`, the driver is called again, no engine session starts, and the record is `completed`.
  - The same first launch with the driver answering `stopped: kill-switch` is not `completed` either.
  - The same first launch with no check configured and `stopped: stop` is `completed`, as today.

**Verification:**

- Both test files pass through the single-file command, `npm test --workspace cli -- test/<name>.test.mjs`, with the existing no-check case over `ALL_DONE_LEDGER` unedited.
- `grep -n "hr_end_of_run_checks_configured" cli/templates/scripts/autonomous-watcher.sh` shows it called with `$MAIN_REPO`, in `planning_driver_ready` and in `classify_run_exit`, and never with the worktree.

**Deviations from plan:**

- **Assumption:** an exit `3` whose first line is not `stopped: <kind>` sets `PLANNING_DRIVER_STOP_KIND` to `unreadable`, so with a check configured a finished ledger is recorded `paused` rather than `completed`. The plan names no value for that case; it is one `case` arm in `planning_driver_run`, so it is reversible.
