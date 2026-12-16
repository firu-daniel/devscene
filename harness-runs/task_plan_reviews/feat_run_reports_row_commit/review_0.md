# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` — case (a) plants the refused line on the setup row's call, not the statistics row's**
   Task 3 brackets every `run_setup` call as well as every table row ("bracket each `run_setup` call in the setup loop, and each `await runner(…)` in the table loop"), and the suite's `_done_request` → `_request` runs the real setup table (`setup = SETUP_TABLES["task"]`; every existing done-table case's log opens with `_SETUP_PASSED`). So with `run_reports` set, the first call to the monkeypatched `commit_row_reports` is the setup row's, not the statistics row's. Case (b) of the same bullet says so ("Any setup row the request runs adds its own call ahead of these"), but case (a) still has the fake return the planted line "on its first call" and expects it after `[stats-drive] fake Ds row ran`.
   **Raised against:** "returns `"run-reports: not committed — planted"` on its first call and `None` after. … (a) The log orders `[stats-drive] fake Ds row ran`, then `[run-drive] run-reports: not committed — planted`, then the observations row's line"
   **Must hold:** The fake's planted line is returned on the call made after the statistics row, so case (a)'s literal log order follows from the bracket rule the same task builds. The call order the request produces must be stated: setup row, then `Ds`, `Do`, `Dc`.
   **Class:** Wrong build
   **Failure:** If the implementer writes case (a) as specified, then `[run-drive] run-reports: not committed — planted` is narrated right after `[setup-drive] setup: passed` and before `[stats-drive] fake Ds row ran`, so the case's literal ordering assertion fails against the `_drive` that Task 3 itself builds.
   **Fix:** In `task_3_plan.md`'s `tests/test_engine_run.py` bullet, make the fake return the planted line on its **second** call, the first table row's (or on the call after the statistics row, however it is keyed). Spell out the call sequence (setup row with `before` `None`; `Ds` with `None`; `Do` and `Dc` with the statistics fake's bytes). Keep (a)'s order assertion as it is.

2. **`task_3_plan.md` — the engine change leaves `test_run_reports_drive.py` failing at its own commit**
   After Task 3, a reporting row's record commit lands at that row's end. The drive-end `commit_run_reports` then finds the record equal to `HEAD` and makes no commit. The three existing cases of `devscene-flow-host/tests/test_run_reports_drive.py` call `_assert_committed_after_the_observations`, which asserts `run.subjects()[:2] == [RUN_REPORTS_SUBJECT, OBSERVATIONS_SUBJECT]` and `run.files_of("HEAD") == [RUN_REPORTS]`, so all three fail from Task 3's commit until Task 4 lands. Task 3 does not edit that file and explicitly excludes it, and the story index's `## Context` accepts the gap ("Between the engine change and the drive-suite task, `test_run_reports_drive.py` still expects the old drive-end order"). `finding_grades.md` → `## Calibration` grades "A task breaks an existing test it does not edit" as Must Fix, Wrong build.
   **Raised against:** "This task does **not** touch `tests/test_run_reports_drive.py` or `tests/observed_run.py`, which are **Task 4's**."
   **Must hold:** Every task's commit leaves passing every existing test that its change affects and that it does not edit. The task that changes `_drive` updates every existing expectation that change falsifies. Each file still has one owning task (step 8), and every task stays within the 20-point / 5-`**Work:**`-bullet budget.
   **Class:** Wrong build
   **Failure:** If the implementer follows `task_3_plan.md`, then at the Task 3 commit `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_drive.py` fails all three existing cases on `run.subjects()[:2] == [RUN_REPORTS_SUBJECT, OBSERVATIONS_SUBJECT]`, a test Task 3 does not edit.
   **Fix:** Restructure `task_3_plan.md` and `task_4_plan.md`:
   - The engine-change task also owns `tests/test_run_reports_drive.py`'s helper swap (`_assert_committed_after_the_observations` → the new-order helper) and its header sentence.
   - To keep within five `**Work:**` bullets, move that task's new `tests/test_engine_run.py` cases into a following task.
   - Put Task 4's new end-to-end cases (both reviewer rows, unchanged row, refused row commit) in a new suite file Task 4 owns, alongside its `observed_run.py` marker. That way no two tasks edit `test_run_reports_drive.py`.
   - Drop the Context sentence that accepts the gap.

3. **Index structure — `Top risks:` is seven sentences and names one task's test-file targets**
   Graded against `task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet. That bullet requires a `Top risks:` paragraph of "2–3 sentences" and places one task's own work in its per-task file. The Context word count, 460, is within the 500-word cap, but the `Top risks:` paragraph runs to seven sentences. Its last sentence names per-task test targets: "Task 3 updates `test_run_driver_walk.py` and Task 4 updates `test_run_reports_drive.py`."
   **Raised against:** "**Top risks:** The likeliest failure is a commit after a row that changed nothing. … The third risk is existing suites that pin the old drive-end commit order. Task 3 updates `test_run_driver_walk.py` and Task 4 updates `test_run_reports_drive.py`."
   **Must hold:** The story index's `Top risks:` paragraph is 2–3 sentences naming the likeliest failure modes and the task guarding each. No task's own targets or test files appear in `## Context`.
   **Class:** Broken contract
   **Failure:** If the story index is checked against `task-plan-writer.md` step 7 (a), then its `Top risks:` paragraph counts seven sentences where the bullet admits 2–3, and it carries per-task test-file targets the bullet sends to the per-task files.
   **Fix:** In `feat_run_reports_row_commit_story_plan.md` → `## Context`, condense `Top risks:` to at most three sentences, each risk naming its guarding task by number only, and drop the file names. Leave which suite each task updates to `task_3_plan.md` / `task_4_plan.md`, which already state it.

## Should Fix
- `task_4_plan.md`, the "both reviewer rows in one drive" case: "the skeptic review row's first commit" is to be identified by its subject, taken from `task_skeptic_review.graph.json` and `ucl_artifact`. That subject, `chore: add code review for feat_x` (`unit-commit-lib.sh` → `ucl_review_kind_subject`, reached by `commit_review`'s `--unit review_plan_file`), is also the branch review row's first commit subject. State which occurrence is meant, the newest in `run.subjects()`'s newest-first list, so the ordering assertion is not written against the branch review's commit.

## Nice to Have
- `task_2_plan.md` → `### Targets` lists the module docstring's *"Deliberately not covered"*, but the `**Work:**` bullet leaves it unchanged. Drop it from the target line.
