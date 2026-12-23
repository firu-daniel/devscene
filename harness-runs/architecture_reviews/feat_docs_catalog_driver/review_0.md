# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_12_plan.md` — the new engine row has no `_ROW_RUNNERS` entry** — violates `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A new engine row*.
   That row requires three items with a new engine row: its `PHASE_TABLES` row, its runner in `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_ROW_RUNNERS`, and its resolved check. Task 12 adds the `PHASE_TABLES` row and then only says to run "the row", so no task registers a runner. `_ROW_RUNNERS` is the one table that routes a row's flow to its runner; every existing row has an adapter there over `_single_row_request`.
   The story index's Scope register row 16 says the engine-row rule "does not fit the `docs` engine's row". That holds for the resolved check only: the row owns no ledger entry, so there is no mark to resolve by. Nothing about the missing ledger prevents a `_ROW_RUNNERS` entry, so the claim does not cover this item.
   **Raised against:** "then the row, through `_committing_reports`"
   **Must hold:** Task 12 calls for a `_ROW_RUNNERS` entry for `docs_catalog_documents`, and the `docs` branch of the drive takes the row's runner from that table.
   **Class:** Broken contract
   **Failure:** If the implementer builds Task 12 as written, then `PHASE_TABLES["docs"]` holds a row whose flow has no `_ROW_RUNNERS` entry, the accompanying item `.claude/context/devscene-flow-host.md` requires for a new engine row.
   **Fix:** In Task 12's second Work bullet, add an adapter over `run_catalog_row(_single_row_request(…))`, registered in `_ROW_RUNNERS` under `DOCS_CATALOG_PHASE.flow`, and have the `docs` branch look the runner up there. State that the row has no resolved check because it owns no ledger entry. Narrow Scope register row 16's reason in `feat_docs_catalog_driver_story_plan.md` to the resolved check.

2. **`task_2_plan.md` — Verification asks for tree guards the task neither creates nor edits** — violates `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   Point 4 says no plan names a tree guard the task neither creates nor edits. The unit loop selects guards itself, under point 7. The task's targets are two plugin documents.
   **Raised against:** "The tree guards this change selects pass, `test/untrusted-input-corpus.test.mjs` among them."
   **Must hold:** No Verification bullet of Task 2 names or asks for a tree guard or any other test file.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2's first Verification bullet, then it is sent to run `test/untrusted-input-corpus.test.mjs` on the plan's instruction, a run the test-run rule forbids a plan to ask for.
   **Fix:** Delete the first Verification bullet. Keep the comparison with the two agents' `Catalog` shapes and the `INDEX` check.

3. **`task_4_plan.md` — Verification asks for `test_setup_functions.py`, which the task does not edit** — violates `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   `### Targets` lists `devscene-flow-host/tests/test_docs_checklist.py` as the only test file.
   **Raised against:** "`devscene-flow-host/tests/test_docs_checklist.py` and `test_setup_functions.py` pass."
   **Must hold:** Task 4's Verification names no test file outside the ones the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 4's first Verification bullet, then it runs `test_setup_functions.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_docs_checklist.py` alone. To cover the moved constant, add a check by reading: `setup_functions.py` imports `DOCS_CHECKLIST` from `records/branch_artifacts.py` and defines no copy.

4. **`task_9_plan.md` — Verification asks for `test_docs_next_target.py`, which the task does not edit** — violates `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   `### Targets` lists `devscene-flow-host/tests/test_next_catalog_entry.py` as the only test file.
   **Raised against:** "`devscene-flow-host/tests/test_next_catalog_entry.py` and `test_docs_next_target.py` pass."
   **Must hold:** Task 9's Verification names no test file outside the ones the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 9's first Verification bullet, then it runs `test_docs_next_target.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_next_catalog_entry.py` alone. If the shared record test moves to `docs_progress.py`, put its direct cases in `test_docs_progress.py`, add that file to `### Targets`, and name it in Verification.

5. **`task_10_plan.md` — Verification asks for `test_docs_document_commits.py`, which the task does not edit** — violates `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   `### Targets` lists `devscene-flow-host/tests/test_catalog_commits.py` as the only test file.
   **Raised against:** "`devscene-flow-host/tests/test_catalog_commits.py` and `test_docs_document_commits.py` pass."
   **Must hold:** Task 10's Verification names no test file outside the ones the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 10's first Verification bullet, then it runs `test_docs_document_commits.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_catalog_commits.py` alone.

6. **`task_13_plan.md` — Verification asks for the two setup-drive suites, which the task does not edit** — violates `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   `### Targets` lists `docs_catalog_drive_run.py`, a support module, and `test_docs_catalog_documents_drive.py`. The two setup suites are Task 12's targets, not this task's.
   **Raised against:** "`test_docs_catalog_documents_drive.py`, `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py` pass."
   **Must hold:** Task 13's Verification names no test file outside the ones the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 13's first Verification bullet, then it runs `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py`, test files the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_docs_catalog_documents_drive.py` alone. State the constraint on the support module as a property: the names and defaults of `DocsCatalogRun` that the setup suites use keep their meaning.

## Should Fix
- **`task_9_plan.md` and `task_10_plan.md` — the shared code's owner modules are not in `### Targets`.** Task 9 may move the record test out of `host/docs_next_target.py` into `host/docs_progress.py`. Task 10 must share the choice of register entries, which today is the private `_report_entries` and `_step_entries` of `host/docs_document_commits.py`. Neither task lists those modules, so an implementer held to its targets would have to copy the code. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility that already has a home does not get a second one. Add the modules to each task's targets and name the module that will own the shared function.
- **`task_4_plan.md` — `existing_documents(entry, docs_root)` cannot name the file in its `RecordError`.** `.claude/context/devscene-flow-host.md` → `## Errors` requires a one-line message naming the file and the cause. `catalog_entry(entry, path)` takes the path for this; `existing_documents` does not. Give it the checklist's path too.

## Nice to Have
- **`task_18_plan.md` and `task_19_plan.md` — the comment in `cli/src/config/model.ts` is rewritten before the schema description it condenses.** `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` puts the schema first. No key or type changes, so nothing fails in between; Task 18 could state the sentence Task 19 will use.
