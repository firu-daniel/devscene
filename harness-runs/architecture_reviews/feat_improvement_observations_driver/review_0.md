# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_17_plan.md` asks for a run of a test file the unit does not edit** — rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   The `**Verification:**` bullet requires `tests/test_statistics_step.py` to pass. That file is not in the task's `### Targets`, and the task itself says it is not edited. A plan may name only the unit's own new or edited test files. The existing statistics suite is graded by the full run at Phase G.
   **Raised against:** "`tests/test_observations_step.py` passes, and so does `tests/test_statistics_step.py`, unedited."
   **Must hold:** No `**Verification:**` bullet in `task_17_plan.md` requires a run of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 17 does the Verification step "and so does `tests/test_statistics_step.py`, unedited", then the unit runs a test file it neither created nor edited, which is a run the test-run rule forbids.
   **Fix:** Keep `tests/test_observations_step.py` passes as the test bullet. Replace the second half with a check that needs no run, for example: `git diff --name-only` does not list `devscene-flow-host/tests/test_statistics_step.py`, and the log and observation literals in `host/statistics_step.py` read the same as before the move.

2. **`task_18_plan.md` asks for a run of two test files the unit does not edit** — rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   The first `**Verification:**` bullet requires `tests/test_statistics_run.py` and `tests/test_statistics_drive.py` to pass unedited. Neither is in `### Targets`; the only test file this task creates or edits is `tests/test_single_row.py`.
   **Raised against:** "`tests/test_statistics_run.py` and `tests/test_statistics_drive.py` pass unedited."
   **Must hold:** No `**Verification:**` bullet in `task_18_plan.md` requires a run of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 18 does the Verification step "`tests/test_statistics_run.py` and `tests/test_statistics_drive.py` pass unedited", then the unit runs two test files it neither created nor edited, which is a run the test-run rule forbids.
   **Fix:** Keep `tests/test_single_row.py` passes as the test bullet. Replace the rest with a check that needs no run, for example: `git diff --name-only` lists neither statistics suite, and `host/statistics_run.py` still exports every name those suites import. The existing bullet on `start_run` / `continue_run` stays.

## Should Fix
1. **`task_1_plan.md`, the `node schemas/validate.mjs validate …` bullet** — this runs the driver of gate leg `3g` directly (`docs/development.md` → `## 5. Verifying a change`, Gate 3; `package.json` → `validate:graphscene-schema`). Whether a one-file call counts as running "a gate script" under `plugin/instructions/unit_loop_core.md` → `## The test-run rule` is not settled: earlier task plans carry the same bullet, and at least one unit deferred it as a gate command (`harness-runs/task_plans/feat_skeptic_review_driver/task_1_plan.md`). Task 23 wires the graph into `validate:graphscene-schema`, so Phase G checks it either way. A `jq empty` parse check plus a read against the sibling graph would avoid the question.
