### Task 12 — Classify a docs run stopped before its closing steps as unfinished

**Goal:** Never report a docs catalog run as `completed` when the run driver stopped after the last box was ticked and before it tried to write and commit the section, whether or not an end-of-run check is configured.

**Depends on:** Task 7, whose graph writes the section after the last box. The driver can answer a clean stop over a finished checklist only before those steps, or from the end-of-run checks, whose stop is a park.

**What holds today.** In `classify_run_exit`, a finished checklist after `stopped: stop` or `stopped: kill-switch` is `completed` when no check is configured. `stopped: unfinished` is already handled there and does not change. A pause and a job out of time write `PAUSE_ACK`, and are classified before this code.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — `classify_run_exit`, its comment, and the header passages on the docs sequence and on what a ready resume runs.
- `cli/test/watcher-planning-driver.test.mjs` — the docs cases.

**Work:**

- [ ] In the `finished:*` arm: for the `docs` engine, any stop kind but `unfinished` makes the ledger state `unfinished` with the detail `the run's closing steps are still owed: the run driver answered 'stopped: <kind>'`, without asking whether a check is configured. The `task` and `user_review` engines keep today's test and today's text.
- [ ] Task 17 has `/devscene:branch-status` match the words `the run's closing steps are still owed` in the log line, so spell them exactly.
- [ ] Update the comment above `classify_run_exit`, the one above `planning_driver_run`, and the header: a docs run's closing steps are its section of the run summary and the end-of-run checks, and the checklist cannot show that they are owed.
- [ ] Tests: the case that expects `completed` with no check configured now expects `paused` / `unfinished`, the new detail in the log and in the one local notification, and a resume that calls the driver again and completes. The two cases with a check configured expect the new detail. Add `kill-switch` with no check, and one job-mode case: the bounded relaunch calls the driver again.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The task-engine and round cases on `the end-of-run checks are still owed`, and the one on a run an engine session finished, pass unedited.
- The new code runs under Bash 3.2.
