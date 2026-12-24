### Task 12 — Move the docs-phase and round-start suites off a hand-off at an unowned entry

**Goal:** The suites that drive a shortened phase table over a ledger with later entries open end at a stop the driver still has once such an entry is a fault.

**Depends on:** Task 10, which edits `docs_drive_run.py` and `test_docs_survey_drive.py` for the docs phase found off and the unreadable list. After it, no case in either ends at `Dd`, and the constant `HANDS_OFF_DD` is gone.

**Why these suites end where they do today.** `run_engine` hands off at an open entry no row of its table owns, whether it meets one before an unresolved row or is left with one after the last row. Task 13 makes that a `ValueError`. Two groups rely on it only to stop:

- `docs_drive_run.py` runs the Run gates, docs and statistics rows over a ledger whose `Do`, `Dc` and `D` are open, so each completed drive returns `("handed_off", "Do")`.
- `test_user_review_setup_drive.py` patches `run_driver.PHASE_TABLES["user_review"]` to `()`, so each drive that gets past the round's start answers `next: R1`. The drive writes that ledger itself, so its entries cannot be planted as resolved.

**What this task does not do.** It changes no source module: every new stop already works before Task 13. `DocsDriveRun.drive()` still returns the outcome's kind and `next_entry`; Task 14 drops the second.

### Targets

- `devscene-flow-host/tests/docs_drive_run.py`
- `devscene-flow-host/tests/test_docs_survey_drive.py`
- `devscene-flow-host/tests/test_docs_documents_drive.py`
- `devscene-flow-host/tests/test_docs_documents_failures_drive.py`
- `devscene-flow-host/tests/test_docs_since_survey_drive.py`
- `devscene-flow-host/tests/test_docs_since_survey_resume_drive.py`
- `devscene-flow-host/tests/test_user_review_setup_drive.py`

**Work:**

- [ ] `docs_drive_run.py`: `ledger()` plants `Do`, `Dc` and `D` as `[x]`, and the last line of `ALL_RESOLVED` becomes `[run-drive] hand-off: next done`. State in the module docstring that the entries its table does not own are planted resolved.
- [ ] The five docs suites: replace each expected `("handed_off", "Do")` with `("handed_off", "done")`. Leave every assertion about sessions, commits, lists, prompts and lines as it is.
- [ ] `test_user_review_setup_drive.py`, the stop: the autouse fixture keeps the setup row real and patches `run_driver.PHASE_TABLES["user_review"]` to `(FIX_PLANNING_PHASE,)`, the row that owns `R1`, and `engine_run.run_fix_planning_row` to a fake that returns `RowOutcome("stop")`. A drive that gets past the start then answers exit `3` with `stopped: stop`, then its `consumed:` line where it consumed a pair; a park is still `stopped: park`, so the two cannot be confused.
- [ ] The same suite, its expectations: replace `_HANDED_OFF` and the four literal `consumed: 1` / `next: R1` answers with the new stop, and rename the case and the parameter id that say *"hands off"*. The recorded graph digest now covers both flows, `run_digest(_FLOWS, ("user_review_setup", "user_review_fix_planning"))`, in both cases that compute it. Rewrite the docstring's sentences on handing off at `R1` and on the empty table. Keep every assertion about the ledger, the screened files, the commits and the questions.

**Verification:**

- The six suites pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -nE '"handed_off", "Do"|next Do$|next: R1' -- devscene-flow-host/tests/docs_drive_run.py 'devscene-flow-host/tests/test_docs_*_drive.py' devscene-flow-host/tests/test_user_review_setup_drive.py` prints nothing.
- `git diff` shows changed stops, planted marks, the digest's flows, names and docstrings only: no case and no assertion about sessions, commits or questions removed.
