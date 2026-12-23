### Task 12 — Show an interrupted INDEX through whole drives

**Goal:** Whole drives show that an index interrupted at any point is neither lost nor committed twice, that no commit ever holds its ticked box without it, and that a changed graph asks nothing.

**Depends on:** Task 11, which gives `DocsCatalogRun` its `projectName` and shows the uninterrupted index.

**The rules under test.** They are every entry's. In the same run copy the next launch goes on at the step the last one stopped at; in a fresh clone the unfinished entry starts over. STOP and PAUSE let the running session finish. An overload on every attempt, a killed session and a killed driver have the step made again. A box ticked on disk that no commit holds is opened before anything is committed. With a job's deadline too near for a dispatch, the drive ends before it. A drive that commits the index answers `next: done`.

### Targets

- `devscene-flow-host/tests/test_docs_catalog_index_interruptions.py` (new)

**Work:**

- [ ] Plant a run whose every other entry is ticked and committed, with the `INDEX` open. Follow the shape of `tests/test_docs_catalog_documents_interruptions.py`: its steps, its cuts and its same-copy and fresh-clone parameters.
- [ ] STOP and PAUSE raised in the write, the review and the revision; an overload on every attempt; and a driver killed in each of the three sessions. Each is followed by a launch that finishes the run, with exactly one commit of `docs/INDEX.md`, no half-written text in any commit, and only the sessions its rule allows.
- [ ] A driver killed between the tick and the commit, and one killed right after the commit landed. After the first, the next launch commits the index and its tick together; after the second, it starts no docs agent and makes no second commit.
- [ ] A deadline too near for a dispatch, at each of the three steps: the drive answers `stopped: budget`, and the next job, a fresh clone, starts the index over and leaves the other entries alone.
- [ ] A documents graph changed since the launch that stopped in the middle of the index: no question, and the run finishes. After every case: nothing uncommitted, no question, no ledger.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_catalog_index_interruptions.py` passes.
- No case asserts a duration; each waits only on a session, a file or a process ending.
- The new module opens with the rule it enforces and lists what it leaves out: a failure that is no interruption, and an interruption of the end-of-run checks, which is Task 13's.
