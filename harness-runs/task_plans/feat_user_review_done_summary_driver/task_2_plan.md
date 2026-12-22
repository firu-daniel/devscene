### Task 2 — Never report a round as completed while the driver still owes its end-of-run checks

**Goal:** Make the watcher classify a user-review round whose ledger is finished, but whose driver stopped before the end-of-run checks passed, as it classifies a task run: `paused` / `unfinished`, never `completed`, with the driver launched again on the next resume.

**Background.** The driver runs the configured checks after the ledger's last entry is ticked, so a finished ledger cannot show that they are still owed. `classify_run_exit` already handles this for the `task` engine, by the stop kind `planning_driver_run` leaves in `PLANNING_DRIVER_STOP_KIND`. Task 12 makes the driver run the checks for a round too. `planning_driver_ready` needs no change: a round is ready at every launch, whatever its ledger holds.

**What must not change.** A round an engine session finishes gets no end-of-run checks and is `completed`: `PLANNING_DRIVER_STOP_KIND` is empty then, because the driver exited `0`. A `docs` run never launches the driver, so its stop kind is always empty. A task run's classification stays as it is. `scripts/autonomous-watcher.sh`, the self-adopted copy, is re-rendered after the merge and is not edited.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] **`classify_run_exit`.** In the `finished:*` arm, drop the test of the engine and keep `hr_end_of_run_checks_configured "$MAIN_REPO"`, so any driver stop but `park` over a finished ledger sets `ledger_state=unfinished` and the present `ledger_detail` on either driven engine.
- [ ] **The comments that state the rule.** In the function's comment, *"A `finished` ledger of the `task` engine is `unfinished` too …"* covers both driven engines, and the sentence saying that a `user_review` round runs none goes; add that a round an engine session finished stands, since no driver stop is recorded for it. In `planning_driver_run`'s comment, *"and the engine is `task`"* goes.
- [ ] **The case that pins the old rule.** *"a clean stop over a finished round with an end-of-run check configured: completed, never checks owed"* becomes: the driver answers `stopped: stop` over a finished round with `ONE_CHECK`; the record is `paused` / `unfinished`, no `completed` notification is sent, the one `paused` notification contains *"the end-of-run checks are still owed: the run driver answered 'stopped: stop'"*; then with `RESUME` dropped and the driver answering `next: done`, the driver is called again, no session starts and the record is `completed`.
- [ ] **New round cases**, each with the `ROUND` fixture: `stopped: kill-switch` over a finished ledger with a check configured is `paused` / `unfinished`; `stopped: stop` with no check configured is `completed`; `stopped: park` over a finished ledger, the driver leaving the checks' own `question_1.md`, is `parked` with no `completed` notification; a round whose ledger had `R5` open and whose driver writes it finished and answers `next: done` launches no engine session and is `completed`; and with a check configured, a driver answering `next: R5d` and a session that leaves the ledger finished is `completed` with exactly one session.
- [ ] **The suite's header.** *"a clean stop over a finished round is never reported as end-of-run checks owed"* becomes the new rule, and the sentence on a driver stop over a finished ledger names both engines.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- `git diff` on the watcher touches `classify_run_exit`'s one arm and comments alone.
