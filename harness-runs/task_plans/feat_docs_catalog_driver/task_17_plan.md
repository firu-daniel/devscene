### Task 17 — Read the driver's `unfinished` stop in the watcher

**Goal:** Report a docs catalog run whose driver left an entry open as unfinished, with no engine session, and name the driver's work correctly now that it writes documents.

**Depends on:** Task 12, after which `devscene-run-driver --engine docs` answers `0` with `next: checklist` once only the `INDEX` entry is open, or `3` with `stopped: unfinished` when an entry could not be written or committed. The run log then has the line `[catalog-drive] docs: entry <slug> stays open: <cause>`.

**What already works.** `planning_driver_run` launches no session after any status `3`, and `classify_run_exit` records a zero exit over an open checklist as `paused` with the reason `unfinished`. In a job, the existing bounded relaunch then applies, as it does today when a session leaves an entry open. The hand-off prompt sends the session to the first open entry, which is now the `INDEX`, so the prompt does not change.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] In `classify_run_exit`, when the driver stopped with `unfinished` over an unfinished checklist, say so in the log line and the notification: the run driver left an entry open, and the run log names the entry and the cause. The status, the reason and the job route stay as they are. Every other stop keeps its text.
- [ ] In `planning_driver_run`, change `drive_work` for this engine from `docs run start` to `docs run`, so an overload pause names the right work.
- [ ] Update the header and the function comments where they list the `stopped:` kinds or say that the driver only starts a docs run.
- [ ] In the suite, add: a driver answering `stopped: unfinished` over an open checklist, locally, with no session, the status and reason above, one notification and the new text; the same in a job, with the bounded relaunch calling the driver again; and a resume after it that calls the driver first. Change the overload case to the new wording, and the header where it describes the docs run.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes. The hand-off prompt, and the prompts with the setting off and with `phases.docs` off, are still compared with their present literals.
- No file under this repository's own `scripts/` changes.

**Deviations from plan:**

- **Assumption:** in a job, only the log line carries the new text. The `paused` notification sent once the automatic resumes are used up is `run_job`'s, not `classify_run_exit`'s, and still reads "the session ended before its ledger finished"; the plan names `classify_run_exit` alone and keeps the job route as it is. Reversible: a wording change in `run_job`'s `unfinished)` arm.
