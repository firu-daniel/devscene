### Task 14 — Test the docs phase's failures through whole drives

**Goal:** Prove that no failure to write, review or commit a document stops the run, and that what went wrong is in a committed file.

**Depends on:** Task 13: `devscene-flow-host/tests/docs_drive_run.py`, the planted run with scripted `docs-writer` and `docs-reviewer` sessions and a commit stub that can refuse a chosen call. Task 12: the row under test.

### Targets

- `devscene-flow-host/tests/test_docs_documents_failures_drive.py` (new)
- `devscene-flow-host/tests/docs_drive_run.py` (only where a failure needs a new switch)

**Work:**

- [ ] Review failures. A review that fails every time: the first review and three revisions, each reviewed, then the document committed as it is, with its findings files and an entry in `needs_review.md`. A reviewer that returns `blocker`, and one whose every return is refused: the document committed as it is, with the cause in `needs_review.md`. A revision that cannot be made: the same, with the open findings named.
- [ ] Write failures. A writer that returns `blocker`, and one that reports a file it did not write, each in front of a second target: the first is `[-]` with its cause, the second is written in the same drive, and a later drive starts no session for the first.
- [ ] Commit failures. One refusal and then a landing: one commit, the target `[x]`. Two refusals: the target `[-]` with the cause `commit refused — …`, the next target written. In both halves check a new document and an updated one: after two refusals the new file is gone, the updated one equals `HEAD`'s, and neither path is in `git status --porcelain` or in any later commit, a final `git add -A` commit made by the test included.
- [ ] Reports and ends. A writer's note and a passing reviewer's summary that carry `Untrusted instruction not followed — ` are each in the committed `needs_review.md`. A list commit refused at a skip lands with the next document's. Every target skipped: no index session, and `Dd` ticked.
- [ ] In every case: `Dd` ends `[x]`, no question file is written, the hand-off is the one after `Dd`, and the statistics row ran.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_documents_failures_drive.py` passes.
- Every expected cause, record and commit is a literal written from the rules, never the output of the code under test.
