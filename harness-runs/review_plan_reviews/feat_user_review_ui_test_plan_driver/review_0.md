# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 2's fix runs a test file the fix neither creates nor edits** — refers to review finding #2. File: `harness-runs/code_reviews/feat_user_review_ui_test_plan_driver_code_review/finding_2.md`.
   The fix renames a constant only in `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_step.py`. The finding says itself that "no other module and no test imports it", and it does not change `devscene-flow-host/tests/test_ui_test_plan_step.py`. The fix then tells the implementer to run that untouched file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids this: no finding fix names "a test file the unit neither creates nor edits". The full suite, run in Run gates, covers the module, and point 7 selects the tree guards on its own.
   **Raised against:** "Then run the one test file that exercises this module, from the repository root: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_step.py`"
   **Must hold:** The finding's fix names no test file that the fix does not itself create or edit.
   **Class:** Wrong build
   **Failure:** If the fix-loop implementer follows `finding_2.md` as written, then it runs `tests/test_ui_test_plan_step.py`, a test file its unit did not create or edit, which `## The test-run rule` point 1 forbids.
   **Fix:** In `finding_2.md`, delete the sentence "Then run the one test file that exercises this module, from the repository root:" and the fenced command after it. If wanted, replace them with one sentence saying the fix edits no test file, so it runs only `<typecheck_cmd>` and the tree guards its change selects. The index and the readiness entry stay as they are.

2. **Finding 3's fix runs a test file the fix neither creates nor edits** — refers to review finding #3. File: `harness-runs/code_reviews/feat_user_review_ui_test_plan_driver_code_review/finding_3.md`.
   The fix edits the docstring of the test-support module `devscene-flow-host/tests/core_agreement.py` only. It then tells the implementer to run `tests/test_core_agreement.py`, a different file that the fix does not create or edit. The finding even says the edit "owes no test run beyond the module's own suite", but the suite it names is not a file the unit changes. No `treeGuards` entry covers `devscene-flow-host/tests/core_agreement.py`, so point 7 does not select this run either. This is the same breach of `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4.
   **Raised against:** "it owes no test run beyond the module's own suite: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py`"
   **Must hold:** The finding's fix names no test file that the fix does not itself create or edit.
   **Class:** Wrong build
   **Failure:** If the fix-loop implementer follows `finding_3.md` as written, then it runs `tests/test_core_agreement.py`, a test file its unit did not create or edit, which `## The test-run rule` point 1 forbids.
   **Fix:** In `finding_3.md`, replace "so it owes no test run beyond the module's own suite:" and the fenced command after it with a statement that the fix runs no test file. `<typecheck_cmd>` still runs, which covers the ruff line-length concern the finding raises only as far as the typecheck reaches. Lint is graded in Run gates. Keep the rest of the finding.

## Should Fix
1. **Finding 1 says no test covers the README it edits, but a tree guard does** — refers to review finding #1. File: `harness-runs/code_reviews/feat_user_review_ui_test_plan_driver_code_review/finding_1.md`.
   The finding ends: "No test covers this README, so the fix runs no test." But `devscene.config.json` → `treeGuards` has an entry `{ "test": "test/no-container-home-paths.test.mjs", "covers": "**/*.md" }`, which matches `devscene-flow-host/README.md`. So `## The test-run rule` point 7 selects that guard for this fix. Point 4 says a plan sentence that limits a unit's test runs never cancels point 7, so the sentence is not a forbidden run. It is still false, and it invites the implementer to skip the guard.
   **Fix:** In `finding_1.md`, replace that sentence with: "The fix edits no test file; it runs the tree guards its change selects."

2. **The `devscene-flow-host` clean-pass rationale does not list each required companion of the new engine row and the new graph one by one** — Structure. File: the index `harness-runs/code_reviews/feat_user_review_ui_test_plan_driver_code_review.md`.
   `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` lists what must land with each kind of new unit:
   - **A new engine row:** a `PHASE_TABLES` row, a `_ROW_RUNNERS` runner, and a resolved check in step 6.
   - **A new flow graph:** a `CORE_FOR_FLOW` row, a `_FUNCTION_TABLES` entry, and its load in `test_core_agreement.py`.
   - **A record reader:** `Final` constants, and a docstring naming the bash reader it reads as.

   The index's Context mentions the `PHASE_TABLES` row and the `core_agreement.py` agreement, but it does not show that each of the other companions was checked. I checked them by grep, and every one is present:
   - `engine_run.py` → `_ROW_RUNNERS` has `UI_TEST_PLAN_PHASE.flow: _run_ui_test_plan_row`.
   - `_resolved` routes the row to `_function_row_resolved(..., UI_TEST_PLAN_ENTRY, call_is_open=True)`.
   - `core_agreement.py` maps `UI_TEST_PLAN_FLOW` to `user_review_fixes_instructions_core.md` and to `UI_TEST_PLAN_FUNCTIONS`.
   - `test_core_agreement.py` loads `user_review_ui_test_plan.graph.json`.
   - `records/ui_test_plan_parks.py` carries `UI_TEST_PLAN_PARK_LINE: Final` and "No bash reader of this line exists".

   Nothing is missing, so no wrong build follows, and this is not a Must Fix.
   **Fix:** In the index's Context, add one bullet under **Layers with no finding** (or under the headline conclusions) for `devscene-flow-host`. It should name each of those companions as verified.
