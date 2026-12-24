### Task 9 — Show an interrupted section and the end-of-run checks through whole drives

**Goal:** Prove that a run stopped after its last ticked box and before its section lands it exactly once on the next launch, and that the end-of-run checks cover the section.

**Depends on:** Task 8, which gives `tests/docs_catalog_drive_run.py` → `DocsCatalogRun` a `summary_script=True` option: a fake `run-summary.sh` that appends one section under `## Docs catalog run`, can fail or end the section with `UNFIXED`, and a wrapper that commits `run-summary` and can refuse it or end the driver before or after it lands.

### Targets

- `devscene-flow-host/tests/test_docs_catalog_summary_interruptions.py` (new) — the interrupted drives.
- `devscene-flow-host/tests/test_docs_catalog_end_of_run_drive.py` — the section and the checks.

**Work:**

- [ ] Interruptions, each followed by a launch in the same copy and, in a second case, in a fresh clone (`clone_afresh`): STOP, PAUSE and the kill switch found at a launch over a finished checklist; a driver killed right after the last document's commit; one killed between the section's write and its commit; one killed right after the section's commit. Every following launch starts no docs agent, asks nothing, and leaves one `chore: Add run summary for feat_x` commit on the branch.
- [ ] The job's time: with `HARNESS_JOB_DEADLINE_EPOCH` in the past over a finished checklist the drive answers `stopped: budget` and writes no section; with it unset, the next drive writes it.
- [ ] After a refused section commit, a launch in the same copy and one in a fresh clone each land it once.
- [ ] End-of-run checks: with a section ending in `UNFIXED`, the section's commit comes first, then `chore: Apply end-of-run fixes for feat_x` holding the corrected summary; a killed fix that changed the summary is followed by a launch that adds no second section and makes no second `run-summary` commit.
- [ ] A park of the checks, once answered, leaves the section as it was.

**Verification:**

- Both files pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- The existing cases of `test_docs_catalog_end_of_run_drive.py` pass unedited.
- No case asserts a duration, and no flow-progress ledger exists after any drive.
