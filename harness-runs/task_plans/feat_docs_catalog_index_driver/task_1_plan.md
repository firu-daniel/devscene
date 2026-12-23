### Task 1 — Classify a docs run whose end-of-run checks are owed as unfinished

**Goal:** A docs run whose checklist is finished, but whose run driver stopped before the configured end-of-run checks passed, is `paused` with `pause_reason` `unfinished` and never `completed`, as a task run and a user-review round already are. So is a docs run whose driver answered `stopped: unfinished`, whatever its checklist on disk says and whether or not a check is configured.

**Background.** `classify_run_exit` reads a docs run's checklist through `hr_run_ledger_state`. For a finished ledger it asks whether the driver stopped on a kind other than `park` (`PLANNING_DRIVER_STOP_KIND`) while the main checkout configures a check (`hr_end_of_run_checks_configured`), and today leaves the `docs` engine out of that question. A later task makes the driver run the checks for this engine too, and answer `next: done` only once they passed. An engine session's run records no driver stop, so its finished checklist stays `completed`, whatever checks are configured: that must not change.

On a docs run, `stopped: unfinished` means that an entry was not written or not committed. The driver ticks a box on disk before the commit and opens it again when the commit is refused. When that also fails, on a full disk for example, the checklist on disk reads as finished although no commit holds the entry. The driver's answer therefore outranks the checklist: a run classified `completed` gets no next launch, and only a next launch opens such a box again.

**Where this task stops.** The hand-off to an engine session, its prompt and the driver's readiness are Task 2's, in the same two files.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — `classify_run_exit`, its comment, and the sentences of `planning_driver_run`'s comment about this rule.
- `cli/test/watcher-planning-driver.test.mjs` — the cases and the header sentence about a docs run's classification.

**Work:**

- [ ] `classify_run_exit`: in the `finished:*` arm, first settle a `docs` run whose stop kind is `unfinished`: its `ledger_state` becomes `unfinished`, without asking `hr_end_of_run_checks_configured`. For every other stop kind, and for the other engines on every kind, `hr_end_of_run_checks_configured "$MAIN_REPO"` alone decides, so drop the test that leaves out the `docs` engine. `finished:` and `finished:park` keep passing through.
- [ ] `classify_run_exit`: set `driver_left_open` only when the checklist itself was read as open. For the finished checklist after `stopped: unfinished`, `cause` is `the run driver answered 'stopped: unfinished' although the checklist on disk reads as finished; the run log names the cause`, in the log line and, followed by ` — run /devscene:branch-resume $branch to continue`, in the local notification. Neither contains `the end-of-run checks are still owed`, `left an entry open` or the text that a session ended before its ledger finished.
- [ ] Correct the comments that say a finished docs checklist always stands: in `classify_run_exit`'s header comment (**THE LEDGER SPLITS ONLY THE ZERO-EXIT ARM**) and at the end of `planning_driver_run`'s. State that all three engines owe the checks after a driver stop, that a docs run's `stopped: unfinished` is `unfinished` over a finished checklist too, with or without a check configured, because the tick may be in no commit, and that a run an engine session finished owes none.
- [ ] Tests: replace the loop *"a finished docs checklist with … its driver stopped: stop: completed from the checklist"*. With a check configured, `stopped: stop` and `stopped: kill-switch` are each `paused` / `unfinished`, with no `completed` notification and the owed-checks detail in the log. With none configured, `stopped: stop` is `completed`. Add `stopped: unfinished` over a finished checklist, once with a check configured and once with none: each is `paused` / `unfinished` with no session and no `completed` notification, and the log and the one `paused` notification carry the new detail and none of the three texts the bullet above rules out.
- [ ] Tests: add a finished checklist with a check configured and the key off: one engine session, no driver call, `completed`. Bring the suite header's sentence on a docs run's classification in line.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- An open checklist after `stopped: unfinished` still gives `the run driver left an entry open (checklist 1/3); the run log names the entry and the cause`, unchanged.
- The `task` and `user_review` cases of the same suite pass unedited.
