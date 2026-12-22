### Task 17 — Record the round's digest decision in `docs/flow-graph-walker.md`

**Goal:** Add the dated decision record for a round's clarification digest on the run driver, with each decision's reason, its accepted costs, what it supersedes and what no real run has shown yet.

**Depends on:** Tasks 7, 8, 9 and 11, whose names it cites: `host/clarification_digest_step.py` → `ClarificationDigestFunctions` (`leave_clean`), `host/review_digest_run.py` → `run_review_digest_row`, `REWRITE_LINE` and `unfinished_digest_paths`, `host/fix_item_entry.py` → `reopen_uncommitted_tick`, `host/phases.py` → `REVIEW_DIGEST_PHASE`; and Tasks 12 and 13, whose suites hold the behaviour.

This is the catch-all layer's task: its implementer reads every configured layer's conventions document. Earlier dated sections are records and are not edited.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **The section.** `### A user-review round's clarification digest`, directly after `### A user-review round's closing observations`, in that section's form, opening **Decision 2026-12-22 (`feat_user_review_digest_driver`).** It names the graph, the row, its entry `R5c`, its prefix `[rounddigest-drive] ` and the hand-off at `R5`.
- [ ] **The decisions, each with its reason:**
  - a script writes the blocks, in the task run's driver format, and no agent does (decided 2026-12-14 for the task run, now for a round);
  - one digest per branch, a block only for a number that has none, and no block ever changed; so a round whose recreated run copy numbers its questions from 1 again gets no second block for a number already there;
  - the step is best-effort and never parks the round; a failed step also leaves no digest modified or staged, because a round's working tree check runs on every launch;
  - a drive stopped inside the step runs it again from `write` while `R5c` is open in `HEAD`, because a job's next checkout lacks the uncommitted file; a tick only the disk holds is reopened first, because the gate and the setup row commit the ledger as it is on disk;
  - the working tree check leaves the digest out while `R5o` is resolved and `R5c` open in `HEAD` (decided 2026-12-22), because every stop inside the step would otherwise need a person. **Cost:** a person's uncommitted edit of the digest in that window cannot be told from the step's own;
  - a job whose time does not fit the step stops before it;
  - the engine session skips Override J when `R5c` is resolved and reports the driver's blocks, told from its own by their bare heading;
  - this work is unreleased, so a round in flight gets no migration and may park once on the graph-change question.
- [ ] **What it supersedes:** in `### A user-review round's closing observations`, the hand-off at `R5c`; in `### A user-review round's closing entries`, that the digest stays with the engine session.
- [ ] **Not yet run.** No real run has walked the row. Name what one must still show (the digest commit on a real round, a session entering at `R5` that writes no digest and reports the driver's count, a job stopped before the step and continued by the next), and the suites that hold it with agents stubbed: `test_user_review_digest_drive.py` and `test_user_review_digest_interruptions.py`.

**Verification:**

- `git diff` on the file only adds lines.
- Every symbol and file the section cites exists: grep each.
