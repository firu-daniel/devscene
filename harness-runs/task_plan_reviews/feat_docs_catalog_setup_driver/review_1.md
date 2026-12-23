# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` — the drive suites wait out the real retry backoff, a mistake the lessons ledger records**
   Task 7 has a case where the reviewer "fails on every attempt", and Task 8 has one with "three undelivered reviewer sessions in a row". Both retry inside one drive. `host/run_control.py` → `planning_limits` reads the wait between attempts from `PD_BACKOFF_SECS`, and unset it is 60 seconds; `graphscene/src/graphscene/engine/set_execution.py` sleeps that long before each retry. Neither task sets the variable. The suite Task 7 names as its **Source:**, `devscene-flow-host/tests/test_user_review_setup_drive.py`, does not set it either, because it has no retried case, and the package has no `conftest.py` that would.
   `harness-runs/lessons.md` → `## Tests and tree guards`: *"When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override capped at the production value, and have the end-to-end suites set the override to 0."*
   **Raised against:** "a reviewer that fails on every attempt, which parks once with the screen's halt question"
   **Must hold:** Every drive the Task 7 support module runs, for its own suite and for Task 8's, retries with no real backoff.
   **Class:** Broken contract
   **Failure:** If the implementer writes "a reviewer that fails on every attempt" over a support module that follows the named source suite, then that drive sleeps 60 seconds before each retry, and so does each three-undelivered drive in Task 8, which the ledger rule forbids.
   **Fix:** In `task_7_plan.md`, add to the support-module Work bullet that the module sets `PD_BACKOFF_SECS` to `0` for every drive, as `docs_drive_run.py` and `fix_plan_drive_run.py` do, and state it in **What Task 8 consumes.** In `task_8_plan.md` → `**Depends on:**`, restate that the module's drives retry with no backoff.

2. **`task_8_plan.md` — the new suite's required header is not called out**
   `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*, requires the header `.claude/context/conventions.md` → `## The testing bar` describes: a module docstring opening *"The rule this file exists to enforce"* that also names any documented behaviour left uncovered. Task 7 states this for its suite. Task 8 creates `test_docs_catalog_setup_interruptions.py` and mentions no header in its Work or Verification. Round 0 listed this as a Should Fix; a missing member of a unit's required set is a Must Fix under the architecture check, so it is regraded here.
   **Raised against:** "`devscene-flow-host/tests/test_docs_catalog_setup_interruptions.py` (new)"
   **Must hold:** Task 8's own file calls out the header its new test file must carry.
   **Class:** Broken contract
   **Failure:** If the implementer creates `test_docs_catalog_setup_interruptions.py` from Task 8's Work bullets alone, then the suite lands without the opening rule and the list of uncovered behaviour that the layer's conventions document requires of every test file.
   **Fix:** In `task_8_plan.md`, extend the first Work bullet: the suite's docstring opens *"The rule this file exists to enforce"*, states the behaviour it holds, and lists what it leaves to `test_docs_catalog_setup_drive.py` and the other suites.
