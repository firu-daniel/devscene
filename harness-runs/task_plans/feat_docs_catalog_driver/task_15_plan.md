### Task 15 — Prove an interrupted run goes on at its step

**Goal:** Show that a docs catalog run stopped at any step goes on at that step in the same run copy, and starts the unfinished entry over in a fresh checkout, with no entry lost or committed twice.

**Depends on:** Task 14, after which `docs_catalog_drive_run.py` → `DocsCatalogRun` scripts the agents and the commit wrapper, runs a drive as a process it can end with `SIGKILL`, and can replace the run copy with a fresh clone.

**The contract under test.** After an interruption the next launch screens the checklist again, then goes on: a writer cut short writes again, a review cut short is made again without a new writing, a revision cut short is made again, and a finished review is only committed.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_documents_interruptions.py` (new)

**Work:**

- [ ] Cover STOP, PAUSE, an API overload on every attempt and `SIGKILL`, each while the writer, the reviewer and the revising writer runs, and each resumed in the same copy and in a fresh clone. Assert which sessions the next launch starts.
- [ ] Cover `SIGKILL` between the tick and the commit, and just after the commit landed. In the first case the next launch opens the box again before anything is committed, then commits the document and its tick together. In the second it goes on at the next entry.
- [ ] Cover the kill switch: present at the launch, no session starts at all; raised during a writing, the drive ends before the next session. The launch after it is removed goes on.
- [ ] Cover a job: with `HARNESS_JOB_DEADLINE_EPOCH` too close for a dispatch, the drive answers `stopped: budget` before that step. The next job, a fresh clone with time left, starts the unfinished entry over and leaves the committed ones alone.
- [ ] Cover changed graphs between two launches, after a stop at a node the new graph no longer names and after a stop at one it still has. No question is written and the run goes on. In every case of this file, no ledger exists at the end.

**Verification:**

- `test_docs_catalog_documents_interruptions.py` passes, with no case asserting a duration.
- Each entry's document appears in exactly one commit at the end of every case, and no commit holds a ticked box without its document.

**Deviations from plan:**

- `test_docs_catalog_documents_drive.py`, `test_docs_catalog_documents_failures_drive.py`, `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py` use the changed support module but were not run, since this task does not edit them: deferred to the Run gates phase. That they keep passing rests on reading: with no cut and no call to `kill_at_document_commit` the agent script and the wrapper stub act as before, and `killed_drive` starts the same command with the same environment.
- **Assumption:** a session STOP, PAUSE or the kill switch is raised in finishes first, since the drive reads them only between two steps, so the next launch in the same copy takes the step after it: a review after a finished writing or revision, the commit alone after a finished review. Only an overload and `SIGKILL` cut a session short, and those cases assert that its step is made again. Reversible: it changes test expectations alone.
