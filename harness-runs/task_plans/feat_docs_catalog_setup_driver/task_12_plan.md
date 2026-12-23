### Task 12 — Classify a driven docs catalog run by its checklist alone

**Goal:** Report a driven docs catalog run as today: unfinished while an entry is open, completed when every box is ticked, whatever end-of-run checks are configured. Show the whole sequence in a GitHub job too.

**Depends on:** Task 11, which launches `devscene-run-driver --engine docs` for a ready docs catalog run, then one engine session on `next: checklist`, and which extends `pilotFixture` in `cli/test/watcher-planning-driver.test.mjs` with a docs run holding a committed checklist.

**Background.** `classify_run_exit` reads the checklist through `hr_run_ledger_state`, which already answers `finished` or `unfinished` for `docs`. Its next step turns `finished` into `unfinished` when the driver stopped on anything but a park and an end-of-run check is configured, because the checks are still owed. The driver runs no such check for a docs catalog run, so that step must leave this engine out. Without the change, a finished checklist whose driver answered `stopped: stop` would stay unfinished for ever.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] In `classify_run_exit`, apply the end-of-run step to the `task` and `user_review` engines only. Say so in the function's comment, and in the comment on `planning_driver_run` that describes the zero-exit arm.
- [ ] In `lib/harness-run-lib.sh`, correct the comment on `hr_script_driven_planning`, which names the task and user-review engines only. Change no code there.
- [ ] Add local cases: a session that leaves an entry open is `paused` / `unfinished`, and its resume calls the driver again; one that ticks every box is `completed` with an end-of-run check configured; a finished checklist whose driver answers `stopped: stop` is `completed`, with and without a check configured; a driver park with its question on disk is `parked`, with no session.
- [ ] Add job cases: a job launch makes one driver call with `--engine docs`, then one session carrying `THE RUN DRIVER STARTED THIS DOCS RUN`; a job whose driver pauses is `paused`, and a job resumed with `pause` calls the driver again; a job whose driver exits `2` is `failed`.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes. Its existing cases that a finished task run and a finished round are `paused` / `unfinished` after `stopped: stop` with a check configured are unchanged.
- No file under this repository's own `scripts/` changes.
