# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a verification bullet names a tree guard the task neither creates nor edits**
   `tests/test_layers.py` is a `treeGuards` entry of `devscene.config.json`, covering `devscene-flow-host/src/devscene_flow_host/**`. It is not among the task's `### Targets`. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says that no plan names a tree guard the task neither creates nor edits. Point 7 already has the unit run it, because the task changes files the entry covers.
   **Raised against:** "`tests/test_layers.py` finds no import that points up."
   **Must hold:** No `**Work:**` or `**Verification:**` bullet of Task 2 names a test file that is not one of its targets.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 2 carries out the last `**Verification:**` bullet, then it runs `tests/test_layers.py` as a plan-requested test run, which `## The test-run rule` point 4 forbids for a file the task neither creates nor edits.
   **Fix:** Delete that bullet from `task_2_plan.md`. Where the import direction matters to the implementer, state it as a property of the code with no test named: `host/open_docs_step.py` and `host/docs_phase_changes.py` import nothing from `commands`.
2. **`task_3_plan.md` — a verification bullet asks for the result of two suites the task does not edit**
   `test_review_docs_run.py` and `test_docs_survey_run.py` are not in the task's `### Targets`. Whether they "need no change" can only be shown by running them, and `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4 forbid that run and a bullet that names such a file.
   **Raised against:** "`test_review_docs_run.py` and `test_docs_survey_run.py` need no change. If one does, report it as a deviation."
   **Must hold:** No `**Work:**` or `**Verification:**` bullet of Task 3 names a test file that is not one of its targets.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 3 carries out the last `**Verification:**` bullet, then it runs `test_review_docs_run.py` and `test_docs_survey_run.py`, two test files the task neither creates nor edits, which `## The test-run rule` forbids.
   **Fix:** Replace the bullet in `task_3_plan.md` with the property of the code it stands for: without a `terminal`, `run_review_docs_row` is called as today, with `worked_in_this_drive` alone, and passes on the same arguments; `run_docs_survey_row` keeps its signature. Name neither suite. The Run gates phase runs both.
3. **`task_2_plan.md` — one of the three verified cases cannot pass under the rules the task sets**
   The bullet wants the run's leftover returned "at each of the three points". One point is the commit of an empty survey, where the list is kept. There the run's section on disk is an empty survey, so `parse_docs_section` (`records/docs_targets.py`) returns `None`. `docs_phase_changes` then looks at no document, register or review file ("Without a section of targets for `run` on disk, `documents` and `records` are empty"). The first `**Work:**` bullet defines `runs_docs_changes` as the paths the phase looks at that are the run's, by the same rules. At this point it can name the target list alone, and `_put_back_left` is called with that list in `keep`. Nothing can go back. This was derived by reading the code; no test was run.
   **Raised against:** "`test_docs_survey_step.py`, with `users_checkout` and `leave_clean`, at each of the three points: the user's edited document, `INDEX`, register line and note in a review folder keep their bytes and mode, and the run's leftover goes back."
   **Must hold:** What the verification expects at each of the three points is what `runs_docs_changes`, as the first `**Work:**` bullet defines it, can give there.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 2 writes the case for the commit of an empty survey as the bullet states it, then the case fails, because `runs_docs_changes` names at most the target list there, the call keeps that list, and so no leftover of the run goes back.
   **Fix:** In `task_2_plan.md`, split the bullet. Before `tick_entry` and before `settle_docs_phase_off` skips the entry, with a section of targets on disk, the user's files keep their bytes and mode and the run's leftover goes back. Before the commit of an empty survey, every modified file stays as it is, the list is committed, and no put-back line is narrated. Add to the fourth `**Work:**` bullet that with an empty survey nothing but the list can be shown to be the run's.

## Should Fix
1. **`task_3_plan.md` — a second caller of `ScreenedExecutor` is not named.** `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py` builds one too, for a task run's statistics row, and is in neither `### Targets` nor **What is there.** Say that the new argument defaults to `require_screened_prompt`, or add the file to the targets.
2. **`task_6_plan.md` — targets described, not named.** "the suites beside it that drive a round with `phases.docs` on or end at `next: R5d`" leaves the implementer to find them. The one suite over `RoundPlanningRun` found to turn `phases.docs` on is `test_terminal_round_starts.py` (`_turn_docs_on`), which Task 7 also edits. Name the file, and say which of the two tasks changes that case.
3. **`task_5_plan.md`, `task_10_plan.md`, `task_11_plan.md` — source files the task may edit are not all targets.** Task 10 assigns fixes in `host/docs_phase_changes.py` and `host/open_docs_step.py`, and Task 11 in `host/observations.py`, but neither lists them. Task 5 lists `commands/terminal_run.py` for its docstrings only. List each as a target "only where a case fails".
4. **`task_1_plan.md` — test docstrings that will cite text Task 19 removes.** `test_docs_since_survey_drive.py`, `test_docs_since_survey_resume_drive.py`, `test_user_review_docs_drive.py`, `test_user_review_docs_earlier_sections_drive.py`, `test_user_review_docs_failures_drive.py` and `test_user_review_docs_interruptions.py` say that their commands and commits are literals written from `docs_phase_instructions.md`. After the cut that file holds the prompts alone. No task targets these docstrings.
5. **`task_3_plan.md`, `task_8_plan.md`, `task_9_plan.md`, `task_10_plan.md` — the header a new suite owes is not called out.** `.claude/context/conventions.md` → `## The testing bar` has a Python test file open with *"The rule this file exists to enforce"* and name what it leaves uncovered. Each of these tasks creates a suite, and none has a bullet for it.
6. **`task_1_plan.md` — "The five edited suites pass" does not match the targets.** The task edits six test files: three with cases and three in their docstrings. Name the ones meant.

## Nice to Have
1. **Story index — the ship-order paragraph leaves out `devscene-run-report`.** Task 12 ships before the first `cli` task. The paragraph names every other exception to the configured order.
