### Task 2 — Relaunch the run driver over a finished ledger when checks are configured

**Goal:** Make the watcher launch the run driver, not an engine session, when a run's ledger is complete and the main checkout configures at least one end-of-run check.

**Why it is needed.** The driver runs the checks after the ledger's last entry, `D`, is ticked. If the drive is stopped between that tick and the end of the checks, the next launch finds every entry resolved. `planning_driver_ready` then answers "off", an engine session starts, finds nothing to do, and the run is classified `completed` with its checks never run.

**Where this task stops.** It decides only which process a relaunch starts. Running the checks is the driver's work (Tasks 5 and 6). What this task relies on from the driver is its existing contract, which does not change:

- exit `0` with `consumed:` and `next: done` when the run is finished;
- exit `3` with `stopped: park` and a `question_<n>.md` on disk when it parked.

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
- [ ] `model.ts`: replace the doc comment on `endOfRunChecks?` with one line saying: end-of-run checks, each with its fix script; a run the run driver finishes applies them after its other steps, from the main checkout's scripts, which the generated permission profile protects; absent means none.
- [ ] `plugin-runtime-root-lib.test.mjs`, beside the `hr_script_driven_planning` cases: cover an absent key, `null`, `[]`, one entry, a string value and an unreadable configuration.
- [ ] `watcher-planning-driver.test.mjs`: give `pilotFixture` an option that configures one check, then add three cases over `ALL_DONE_LEDGER` with no answered pair.
  - The driver answers `next: done`: the only call is `uv`, no engine session starts, and the record is `completed`.
  - The driver answers `stopped: park` and leaves a question: no engine session starts and the record is `parked`, not `completed`.
  - `endOfRunChecks` is `[]`: the launch is today's, one engine session and the unchanged off reason.

**Verification:**

- Both test files pass through the single-file command, `npm test --workspace cli -- test/<name>.test.mjs`, with the existing no-check case over `ALL_DONE_LEDGER` unedited.
- `grep -n "hr_end_of_run_checks_configured" cli/templates/scripts/autonomous-watcher.sh` shows it called with `$MAIN_REPO` and never with the worktree.
