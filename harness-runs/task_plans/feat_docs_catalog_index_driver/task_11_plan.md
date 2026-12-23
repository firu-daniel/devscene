### Task 11 — Show the INDEX through whole drives

**Goal:** Whole `devscene-run-driver --engine docs` drives, with stubbed agents over the real graphs and the real `plugin/`, show that the index is written, reviewed, revised and committed as every other entry is, and that a drive which cannot do so leaves its box open.

**Depends on:** Task 10, which left `docs_catalog_drive_run.py` with a fully ticked shared checklist and the other suites on `next: done`.

**The behaviour under test.** The index's document is `docs/INDEX.md`, its slug in the records is `index`, and its title is `<projectName> Docs Index`. Its prompts are the blocks under `` ## Final entry — `INDEX` `` of `plugin/instructions/docs_orchestration_instructions_autonomous.md`. Its commit is `docs: <the document's first heading>`. A drive that leaves an entry open answers `(3, "stopped: unfinished\n", "")` with one line `docs: entry <slug> stays open: <cause>` in its log.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_index_drive.py` (new)

**Work:**

- [ ] `docs_catalog_drive_run.py`: `DocsCatalogRun` plants a `projectName`, takes an optional parity reference name for its configuration, and lets a case turn `phases.docs` off in the run copy alone. State each in the module docstring.
- [ ] The ordinary run: with two entries and the `INDEX` open, the drive writes the two, then the index, one commit each, the index's last and holding `docs/INDEX.md`, the checklist and `reviews/index/review_0.md`. With the `INDEX` alone open, only its writer and reviewer start. The answer is `next: done`, every box is ticked at `HEAD`, nothing is uncommitted, and no ledger, observations file or question exists.
- [ ] The prompts, as whole literals: the writer's, the reviewer's and the revising writer's, with parity on (its gaps line and name) and off (no mention of `parity_gaps.md`), the needs-review line in each.
- [ ] As every other entry: a failed review is revised and reviewed again; after four failed reviews, and when the review could not be made, the index is committed with one `needs_review.md` line under `index`; an instruction an agent reported is one line there, in the index's own commit.
- [ ] Left open, each followed by a launch that finishes the run: a blocked writer, with an earlier `docs/INDEX.md` put back to `HEAD`; a commit refused twice, after which the next launch makes only the commit; another entry left open, so no index session starts. Left open until corrected: a final entry that is another document, with no session for it, no `docs/INDEX.md`, and its line naming the expected path; and `phases.docs` off in the run copy, with no docs agent.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_catalog_index_drive.py` passes.
- The support module fails a case whose drive starts an unscripted agent, asks for another commit, or commits a ticked box without its document, so every case also holds those three.
- Every expected prompt is a literal in the suite, never read from the plugin at run time.
- The new module opens with the rule it enforces and lists what it leaves out: interruptions, and the end-of-run checks.

**Deviations from plan:**

- The plan gives one log line, `docs: entry <slug> stays open: <cause>`, for every drive that leaves an entry open. With `phases.docs` off the driver chooses no entry, so `next_catalog_entry.py` → `CHECKLIST_STAYS_OPEN_LINE` is its line; the case expects `docs: the checklist's open entries stay open: phases.docs is not true`.
