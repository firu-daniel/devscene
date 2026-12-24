### Task 12 — Correct the flow host suites' names and docstrings

**Goal:** the flow host's suites say whose leftovers they test: those of a session typed in a terminal. Every case and every assertion stays, because the driver still meets such leftovers.

**Depends on:** Task 11, which settled the wording for the source modules: a park, block, section or tick on the branch that the driver did not write is a terminal session's.

### Targets

Under `devscene-flow-host/tests/`:

- the shared modules `review_digest_drive_run.py`, `review_docs_drive_run.py` and `ui_test_plan_drive_run.py`
- `test_docs_documents_drive.py`, `test_docs_next_target.py`, `test_docs_since_survey_drive.py`, `test_docs_since_survey_resume_drive.py`
- `test_engine_run.py`, `test_fix_item_answers.py`, `test_phases.py`, `test_review_gates_run.py`, `test_run_complete_drive.py`, `test_run_gates_agreement.py`, `test_run_gates_run.py`
- `test_user_review_complete_interruptions.py`, `test_user_review_docs_earlier_sections_drive.py`, `test_user_review_run_gates_drive.py`, `test_user_review_ui_test_plan_drive.py`

**Work:**

- [ ] Shared helpers and their callers together: rename `by_engine_session` and `as_an_engine_session_writes`, and the parametrize id `engine-session`, to name a terminal session.
- [ ] Test names, docstrings and planted text in the other files: the same change. `test_phases.py`'s case on `E` states who closes that entry now: no driver row does, and a headless run marks it skipped.
- [ ] `test_run_complete_drive.py` points at the `cli` suite for what the watcher does after `next: done`: it starts no session.
- [ ] `test_run_gates_agreement.py`: what it leaves uncovered is whether a live session prints the core's lines.

**Verification:**

- `git grep -niE 'engine[ _-]session' -- devscene-flow-host` has no hits.
- Each edited `test_*.py` file passes; a shared module is covered by the edited files that import it.
- `git diff HEAD -- devscene-flow-host/tests` removes no test function and changes no asserted value but the renamed text.
