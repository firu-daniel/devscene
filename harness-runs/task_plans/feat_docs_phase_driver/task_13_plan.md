### Task 13 — Test the docs phase through whole drives

**Goal:** Hold the docs phase's good endings and its resumes through whole drives of `run_engine`, with real git commits.

**Depends on:** Task 12, which makes the row walk from the survey to the ticked `Dd`. Task 1, whose wrapper forms the stub must mimic: `--artifact docs-document --path <document> [--path <record>]… --push`, with the subject `docs: <new|update> <first heading>`, and `--artifact docs-targets [--path <record>]…`. The agents' answers are those of `plugin/schemas/docs-writer.return.json` and `docs-reviewer.return.json`.

**Where this task stops.** Failures are Task 14's, over the same support module.

### Targets

- `devscene-flow-host/tests/docs_drive_run.py` (new support module)
- `devscene-flow-host/tests/test_docs_survey_drive.py`
- `devscene-flow-host/tests/test_docs_documents_drive.py` (new)

**Work:**

- [ ] Move the planted run of `test_docs_survey_drive.py` (its `_Run`, wrapper stub, ledger and list texts) into `docs_drive_run.py`, opening with *"The rule this module exists to enforce"*. Widen it: scripts for `docs-writer` and `docs-reviewer` sessions that write documents and findings files; a stub that commits the two forms above and can refuse a chosen call; a docs tree with or without `INDEX.md`.
- [ ] `test_docs_survey_drive.py`: where a drive handed off at `Dd` because the list had targets, it now writes them and goes on to the statistics. Keep every case about the survey, the empty survey, a refused list and the docs phase off, with its outcome unchanged. Add: a list holding only another run's section, and one where another run's section stands before this run's, each hand off at `Dd` with no session and no commit.
- [ ] `test_docs_documents_drive.py`, the good endings. Assert each commit's files and subject, the final list, the sessions in order and the hand-off after `Dd`:
  - a new and an updated document, both passing, and the index, which gets no review;
  - no index in the tree, and no index session;
  - a review that fails once, is revised and passes;
  - a missed document that joins the list and is written in the same drive, before the index.
- [ ] The resumes, each ending with one commit per document and one survey in all:
  - a stop between two documents;
  - a stop between writing a document and its review, and between its review and its commit, the document written once;
  - the same stop with the run copy then reset to `HEAD`, as the stall watchdog does, the document written again and committed once;
  - a commit that landed just before the drive was killed, not repeated;
  - a list on which an engine session already wrote the first target, and one whose tick it left uncommitted.

**Deviations from plan:**

- The plan has a document written again after the stall watchdog's reset. That reset (`harness-run-lib.sh` → `hr_run_reset_var`) puts back tracked files only, so it holds for an updated document, which the reset cases use. A new, still untracked document stays on disk and is not written again; `test_a_new_document_the_reset_left_on_disk_is_not_written_again` covers it.
- `test_a_drive_after_the_list_was_committed_repeats_nothing_and_hands_off_dd` became `test_a_drive_after_the_list_was_committed_surveys_nothing_again`: the first drive is now stopped right after the list's commit, since a whole drive no longer hands off at `Dd`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_documents_drive.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_drive.py` passes.
- Every expected list, subject and log line is a literal written from the rules, never the output of the code under test.
