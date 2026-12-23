# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 5 asks for a run of a test file it does not edit** — `task_5_plan.md`. Violates `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4, which `.claude/context/conventions.md` → `## The testing bar` cites.
   The task's `### Targets` lists `tests/test_docs_survey_dispatch.py` as its only test file. Its `**Verification:**` also requires `tests/test_docs_survey_step.py` to pass and says that file stays unchanged, so the task neither creates nor edits it.
   **Raised against:** "`tests/test_docs_survey_dispatch.py` and `tests/test_docs_survey_step.py` pass, the second one unchanged."
   **Must hold:** The Verification section names no test file outside the task's own created or edited test files.
   **Class:** Wrong build
   **Failure:** If the implementer follows the Verification bullet "`tests/test_docs_survey_dispatch.py` and `tests/test_docs_survey_step.py` pass, the second one unchanged", then the unit runs `tests/test_docs_survey_step.py`, a test run the test-run rule forbids for a file it neither creates nor edits.
   **Fix:** Name `tests/test_docs_survey_dispatch.py` alone. Replace the second half with a property checked by reading the diff: `docs_survey_step.py` changes only in the `docs_root` argument of its one `write_section` call. The Run gates phase covers the other suite.

2. **Task 7 asks for runs of three suites it does not edit** — `task_7_plan.md`. Violates `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4, which `.claude/context/conventions.md` → `## The testing bar` cites.
   The task edits the support module `tests/docs_drive_run.py` and creates `tests/test_docs_since_survey_drive.py`. Editing a support module does not make the suites that import it the unit's own test files.
   **Raised against:** "and so do the suites that already import `docs_drive_run.py`: `tests/test_docs_survey_drive.py`, `tests/test_docs_documents_drive.py` and `tests/test_docs_documents_failures_drive.py`."
   **Must hold:** The Verification section names no test file outside the task's own created or edited test files.
   **Class:** Wrong build
   **Failure:** If the implementer follows the Verification bullet "and so do the suites that already import `docs_drive_run.py`", then the unit runs three drive suites it neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `tests/test_docs_since_survey_drive.py` alone. State the regression concern as a property of the diff: every name `docs_drive_run.py` already had keeps its signature and behaviour. The Run gates phase covers the three suites.

3. **Task 8 asks for a run of Task 7's suite** — `task_8_plan.md`. Violates `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4, which `.claude/context/conventions.md` → `## The testing bar` cites.
   The task creates `tests/test_docs_since_survey_resume_drive.py` and edits two support modules. `tests/test_docs_since_survey_drive.py` is Task 7's file and is not in this task's `### Targets`.
   **Raised against:** "and so does `tests/test_docs_since_survey_drive.py`, which shares the support module."
   **Must hold:** The Verification section names no test file outside the task's own created or edited test files.
   **Class:** Wrong build
   **Failure:** If the implementer follows the Verification bullet "and so does `tests/test_docs_since_survey_drive.py`, which shares the support module", then the unit runs a suite it neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `tests/test_docs_since_survey_resume_drive.py` alone. State the regression concern as a property of the diff: existing names in `docs_drive_run.py` keep their behaviour, and a `fake_planning_agent.py` entry without the two new keys behaves as before. The Run gates phase covers the other suite.
