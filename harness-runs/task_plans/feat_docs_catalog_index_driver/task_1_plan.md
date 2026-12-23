### Task 1 — Classify a docs run whose end-of-run checks are owed as unfinished

**Goal:** A docs run whose checklist is finished, but whose run driver stopped before the configured end-of-run checks passed, is `paused` with `pause_reason` `unfinished` and never `completed`, as a task run and a user-review round already are.

**Background.** `classify_run_exit` reads a docs run's checklist through `hr_run_ledger_state`. For a finished ledger it asks whether the driver stopped on a kind other than `park` (`PLANNING_DRIVER_STOP_KIND`) while the main checkout configures a check (`hr_end_of_run_checks_configured`), and today leaves the `docs` engine out of that question. A later task makes the driver run the checks for this engine too, and answer `next: done` only once they passed. An engine session's run records no driver stop, so its finished checklist stays `completed`, whatever checks are configured: that must not change.

**Where this task stops.** The hand-off to an engine session, its prompt and the driver's readiness are Task 2's, in the same two files.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — `classify_run_exit`, its comment, and the sentences of `planning_driver_run`'s comment about this rule.
- `cli/test/watcher-planning-driver.test.mjs` — the cases and the header sentence about a docs run's classification.

**Work:**

- [ ] `classify_run_exit`: in the `finished:*` arm, drop the test that leaves out the `docs` engine, so the arm depends on `hr_end_of_run_checks_configured "$MAIN_REPO"` alone. `finished:` and `finished:park` keep passing through.
- [ ] `classify_run_exit`: set `driver_left_open` only when the checklist itself was read as open. A finished checklist after `stopped: unfinished` with a check configured keeps the detail `the end-of-run checks are still owed: the run driver answered 'stopped: unfinished'` and never says the driver left an entry open.
- [ ] Correct the comments that say a finished docs checklist always stands: in `classify_run_exit`'s header comment (**THE LEDGER SPLITS ONLY THE ZERO-EXIT ARM**) and at the end of `planning_driver_run`'s. State that all three engines owe the checks after a driver stop, and that a run an engine session finished owes none.
- [ ] Tests: replace the loop *"a finished docs checklist with … its driver stopped: stop: completed from the checklist"*. With a check configured, `stopped: stop` and `stopped: kill-switch` are each `paused` / `unfinished`, with no `completed` notification and the owed-checks detail in the log. With none configured, `stopped: stop` is `completed`. Add `stopped: unfinished` over a finished checklist with a check configured, asserting that neither the log nor the notification says an entry was left open.
- [ ] Tests: add a finished checklist with a check configured and the key off: one engine session, no driver call, `completed`. Bring the suite header's sentence on a docs run's classification in line.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- An open checklist after `stopped: unfinished` still gives `the run driver left an entry open (checklist 1/3); the run log names the entry and the cause`, unchanged.
- The `task` and `user_review` cases of the same suite pass unedited.
