### Task 15 — Update the watcher and remote-execution documents

**Goal:** An operator reading `docs/watcher.md` or `docs/remote-execution.md` learns that the driver runs a docs catalog run from start to end, that such a run gets the end-of-run checks, and when it counts as completed.

**Depends on:** Tasks 1, 2 and 9. What they made true:

- With the driver on, no engine session starts on a docs run. The driver answers `next: done`, `stopped: <kind>` or a fault; any other `next:` line on a docs run is a failed run.
- The `INDEX` is written once every other entry is ticked. The final entry must be the `INDEX`, at `INDEX.md` under `docs.root`; another document there stays open and ends the run as unfinished, with the cause in the run log.
- With every box ticked the driver runs the main checkout's `endOfRunChecks`, under `[checks-drive] `. A check that still fails parks the run; after the answer the next launch runs the checks again and starts no docs agent.
- With a check configured, a driver stop on any kind but `park` over a finished checklist is `paused` / `unfinished`, as on the other engines. With none, or on a run an engine session finished, a finished checklist is `completed`.
- A docs launch needs `<root>/instructions/docs_orchestration_instructions_autonomous.md` readable, and no longer the docs command.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`

**Work:**

- [ ] `watcher.md`, **The sequence for a docs catalog run.**: step 4 covers every entry with the `INDEX` last; step 5 gains the final-entry rule and says the `INDEX` is tried again like any entry; replace steps 6 and 7 with the end-of-run checks and with what decides that the run is finished. In the paragraphs after the steps, say that a launch opens no box again while an end-of-run fix is not committed yet, and add the new suites, `test_docs_catalog_index_drive.py`, `test_docs_catalog_index_interruptions.py` and `test_docs_catalog_end_of_run_drive.py`.
- [ ] `watcher.md`, the rest of `### Script-driven planning (opt-in pilot)`: **Where it runs**, **When a launch takes it** (the file list), and the driver's exit table, rows `0` and `3`.
- [ ] `watcher.md`, outside that section: step 7 of the session's exit, the `completed` and `paused` rows of the state table, and the row of `flows/docs_catalog_documents.graph.json`. Each now covers the docs engine where it names a task run and a round alone for the owed checks.
- [ ] `remote-execution.md`, the paragraph on script-driven planning in a job: on a docs catalog run the driver does the whole run, the `INDEX` and the end-of-run checks included, and no engine session starts. What a job boundary costs an unfinished entry stays as written.

**Verification:**

- `git grep -nE "next: checklist|THE RUN DRIVER STARTED THIS DOCS RUN" -- docs/watcher.md docs/remote-execution.md` prints nothing.
- Every sentence of the two files that names a docs catalog run together with an engine session is about a run the driver does not take.
- The file list under **When a launch takes it** equals the `docs` arm of `planning_driver_ready` in `cli/templates/scripts/autonomous-watcher.sh`.
