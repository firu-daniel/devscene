### Task 17 — Drive a round's docs phase through every interruption

**Goal:** A drive that ends anywhere in a round's docs phase leaves `R5d` open on the branch, and the next launch finishes the same work without parking.

**Depends on:** Task 14, `tests/review_docs_drive_run.py` → `ReviewDocsRun`: kills at a commit before or after it landed, the watchdog's reset, and a fresh checkout with or without the saved walk and progress record. Task 13, the working tree check's window. Task 9, the restart from `check`.

**The shared end every case is held to:** the round's section was added by one commit, every target of the earlier sections and of the survey is closed once, each document is in one `docs-document` commit, no half-written text is in any commit, no question was asked, and the last answer is `next: done`.

### Targets

- `devscene-flow-host/tests/test_user_review_docs_interruptions.py` (new)

**Work:**

- [ ] **A drive ended at each point**, each resumed in the same run copy, after a reset and in a fresh checkout: STOP and the kill switch during the survey; a kill right after the list's commit; STOP between two documents; PAUSE before a review; a kill while a writer has a document half written; a kill inside a document's commit, before and after it landed; a kill inside the commit that ticks `R5d`. Before each resume `HEAD` has `R5d` open, the kill after a landed tick excepted.
- [ ] **An API overload and a session with no result** on every attempt, at the survey and at a document: the drive stops with `R5d` open and no target closed, and the next one goes on.
- [ ] **What the next launch finds modified.** With `R5d` open, a half-written tracked document, a modified list and a modified register do not park it. The same document modified once `R5d` is resolved parks it, and so does a modified source file while `R5d` is open, each question naming the file.
- [ ] **A GitHub job's time.** With a deadline too near for a dispatch, set as `tests/test_user_review_statistics_interruptions.py` sets it, the drive stops before the survey, and in a second case before a review, with no session started and nothing uncommitted lost; with the deadline lifted, a fresh checkout holding the restored walk goes on from there.
- [ ] **A tick on disk alone.** `R5d` ticked on disk with the list uncommitted is undone before anything commits the ledger, and the list then lands with its section.

**Verification:**

- `tests/test_user_review_docs_interruptions.py` passes. No case asserts a duration.
- In every resumed case the survey ran twice only when its answer was neither committed nor on disk.

**Deviations from plan:**

- Evidence downgrade, *"`tests/test_user_review_docs_interruptions.py` passes"*: the one run of the whole file passed the 600-second foreground limit, was moved to the background and was stopped there by its time limit, so no single run of the file completed. The claim rests on four foreground runs of the same command given test ids, which together cover all 47 cases: 9, 12, 10 and 16 passed (261 s, 425 s, 293 s and 464 s).
- **Assumption:** the undelivered-answer cases resume in the same run copy only, since the plan asks for the three restarts under its first bullet alone; reversible by adding the `restart` parameter.
- **Assumption:** a register left modified before the round's first document lands in that document's commit, since it cannot be told from the step's own edit; the case asserts that; reversible in that one case.
