### Task 20 — Record the decision to finish a round on the driver in `docs/flow-graph-walker.md`

**Goal:** Add the dated decision record for a round's completion and end-of-run checks on the run driver, with each decision's reason, its accepted costs, what it supersedes and what no real run has shown yet.

**Depends on:** the names it cites, from Task 2 (`classify_run_exit`), Task 5 (`check_completion`, `TERMINAL_ENTRIES`), Task 7 (`host/put_back.py` → `put_back_to_head`), Task 8 (`RunCompleteFunctions`, its `engine`), Task 9 (`run_review_complete_row`, `RERUN_LINE`, `RECHECK_LINE`), Task 11 (`REVIEW_COMPLETE_PHASE`) and Task 12 (`unfinished_end_of_run`); and Tasks 13 to 15, whose suites hold the behaviour.

This is the catch-all layer's task: its implementer reads every configured layer's conventions document. Earlier dated sections are records and are not edited.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **The section.** `### A user-review round's completion`, directly after `### A user-review round's section of the run summary`, in that section's form, opening **Decision 2026-12-22 (`feat_user_review_done_summary_driver`).** It names the graph, the row, its entry `R5`, its prefix `[roundcomplete-drive] `, the end-of-run checks after it, and the hand-off `done`, after which no engine session starts.
- [ ] **The completion decisions, each with its reason:**
  - the section and the `R5` tick land in one commit, writing or committing the section is best-effort, and only a failed completion check parks (decided 2026-12-16 for the task run, now for a round);
  - a script writes the section, and one already in the file is never changed (decided 2026-12-15);
  - a failed step leaves no summary modified or staged, because the next round's working tree check would park on it; a file `HEAD` does not hold stays on disk untracked, for the next round to commit;
  - a drive stopped inside the step runs it again from `check` while `R5` is open in `HEAD`, because a job's next checkout lacks the uncommitted section and a check made before the stop may no longer hold;
  - a parked check whose question is gone runs again, because the watcher archives an answer when a stop ends the launch it was given for.
- [ ] **The end-of-run decisions, each with its reason:**
  - the checks run after every other step that writes a file on the branch, from the main checkout only, and a finding is fixed or the round parks (decided 2026-12-19 for the task run, now for a round);
  - a round an engine session finishes gets none (decided 2026-12-22), because the engine session is removed from headless runs later;
  - the working tree check leaves every path out while `R5` is resolved in `HEAD` and the end-of-run record exists (decided 2026-12-22), because every such stop would otherwise need a person. **Cost:** another uncommitted edit made at that point cannot be told from the step's. A park with no record is answered in the main checkout, so an edit in the run copy still parks then;
  - a driver stop over a finished round, with a check configured, is `paused` / `unfinished`, because the ledger cannot show that the checks are owed;
  - this work is unreleased, so a round in flight gets no migration and may park once on the graph-change question.
- [ ] **What it supersedes:** in `### A user-review round's section of the run summary`, that the engine session runs the script with the setting on; in `### A user-review round's clarification digest`, the hand-off at `R5`; in `### A user-review round's closing entries`, that the completion check and the Done summary stay with the engine session; in `### The start of a user-review round`, that a round gets no end-of-run checks and the watcher never reads its ledger as owing them; in `### The end-of-run checks — a step after the phase table`, that they are a task run's only.
- [ ] **Not yet run.** No real run has walked the row or the checks on a round. Name what one must still show (the section's commit with `R5` on a real round, no engine session and a `completed` notification naming the file, a finding in that section fixed, and a job stopped before the step continued by the next), and the suites that hold it with agents stubbed: `test_user_review_complete_drive.py`, `test_user_review_complete_interruptions.py` and `test_user_review_end_of_run_drive.py`, with `cli/test/watcher-planning-driver.test.mjs` for the launch and the classification.

**Verification:**

- `git diff` on the file only adds lines.
- Every symbol and file the section cites exists: grep each.
