# Architecture review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a `**Verification:**` bullet asks for a tree guard the task neither creates nor edits.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 (*"No plan names a tree guard the task neither creates nor edits"*).
   `devscene-flow-host/tests/test_layers.py` is registered in `devscene.config.json` → `treeGuards` over `devscene-flow-host/src/devscene_flow_host/**`. It is not in the task's `### Targets`. The unit already runs it under point 7, because the task changes three modules the glob covers, so the bullet is not needed. The text was there in round 0, and that review missed it.
   **Raised against:** "`tests/test_layers.py` finds no import that points up."
   **Must hold:** No `**Verification:**` bullet of the task names a test file or tree guard that the task neither creates nor edits. The import direction may be stated as a property of the changed modules.
   **Class:** Wrong build
   **Failure:** If the implementer follows the bullet "`tests/test_layers.py` finds no import that points up.", then it runs a test file the task neither creates nor edits because the plan asks for it, which `## The test-run rule` point 4 forbids.
   **Fix:** Remove the bullet, or replace it with one that names no test, such as: the three changed `host` modules import only from `host`, `records`, `graphscene`'s public surface and the standard library.
2. **`task_3_plan.md` — a `**Verification:**` bullet rests on two test files the task neither creates nor edits.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   `test_review_docs_run.py` and `test_docs_survey_run.py` are not in the task's `### Targets`. Whether they need a change shows only when they are run against the changed `run_review_docs_row` and `run_docs_row`. The text was there in round 0, and that review missed it.
   **Raised against:** "`test_review_docs_run.py` and `test_docs_survey_run.py` need no change. If one does, report it as a deviation."
   **Must hold:** No `**Verification:**` bullet of the task names a test file outside its `### Targets`, and what those suites hold about the headless round and the task run is still stated as behaviour the task keeps.
   **Class:** Wrong build
   **Failure:** If the implementer checks the bullet "`test_review_docs_run.py` and `test_docs_survey_run.py` need no change", then it runs two suites the task neither creates nor edits, which `## The test-run rule` points 1 and 4 forbid.
   **Fix:** Remove the bullet and state the property instead: without a `terminal`, `run_review_docs_row` and `run_docs_row` keep their signature for existing callers and their behaviour. If the task is meant to change or extend either suite, add that suite to `### Targets` with the cases it gains. The Run gates phase runs both suites in any case.

## Should Fix
1. **`task_3_plan.md`, `task_8_plan.md`, `task_9_plan.md`, `task_10_plan.md` — the header of each new test file is not called out.** `.claude/context/conventions.md` → `## The testing bar` has a Python test module open its docstring with *"The rule this file exists to enforce"* and name what it leaves uncovered. Tasks 8 to 10 name a model suite to follow; Task 3 names none.
