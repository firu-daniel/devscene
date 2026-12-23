### Task 14 — Prove an entry left open ends the run

**Goal:** Show that an entry that cannot be written or committed keeps its box open, ends the run with its cause in the log, and is tried again by the next launch.

**Depends on:** Task 13, whose `docs_catalog_drive_run.py` → `DocsCatalogRun` scripts the writer, the reviewer and the commit wrapper, and checks that no commit holds a ticked box without its document.

**The contract under test.** Such a drive answers status `3` with `stopped: unfinished`. The log has one line `[catalog-drive] docs: entry <slug> stays open: <cause>`. No question is written, no later entry is started, and there is no `next:` line, so the watcher starts no engine session.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_documents_failures_drive.py` (new)

**Work:**

- [ ] Let the wrapper stub refuse the nth document commit, with an ordinary refusal or a ref lock.
- [ ] Cover a writer that returns a blocker, one that answers `phase_disabled`, one that fails on all three attempts, one that names another document, and a revising writer that returns a blocker. Each leaves the document as `HEAD` has it. The next launch writes that entry from the start and goes on to the later ones.
- [ ] Cover a document commit refused twice. The box is open on disk and at `HEAD`, and the next launch makes the commit with no writer or reviewer session. Cover the same for an entry whose reviewer returned a blocker: the next launch starts no reviewer, and its commit holds the one register line saying that the review could not be made. Cover a commit refused once, which lands on the second try and does not end the run.
- [ ] Cover an entry the driver cannot work on: no title, a type that is neither `feature` nor `concept`, and a path outside the docs root. No writer starts. An earlier entry's commit stays. After the entry is corrected, the next launch screens the checklist, commits the edit and writes the entry.
- [ ] Cover an instruction a writer reported in an answer that was refused: the entry's later commit carries it in the register.

**Verification:**

- `test_docs_catalog_documents_failures_drive.py` passes.
- Every case asserts the driver's whole answer, the log line and the checklist's bytes, on disk and at `HEAD`.

**Deviations from plan:**

- `test_docs_catalog_documents_drive.py`, `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py` use the changed support module but were not run, since this task does not edit them: deferred to the Run gates phase. That they keep passing rests on reading: with no call to `refuse_document_commits` the wrapper stub acts as before, and no existing name or default changed.
