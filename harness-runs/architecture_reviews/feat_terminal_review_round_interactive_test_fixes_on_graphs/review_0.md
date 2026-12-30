# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_8_plan.md` — a Verification bullet asks for a suite the task does not touch.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   `### Targets` holds `terminal_docs_run.py`, `round_planning_run.py` and `test_round_planning_run.py`. `test_task_planning_run.py` is not among them and no Work bullet edits it; Task 10 is the one that does.
   **Raised against:** "`test_round_planning_run.py` and `test_task_planning_run.py` pass."
   **Must hold:** no `**Verification:**` bullet of the task names a test file that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer does the Verification step "`test_round_planning_run.py` and `test_task_planning_run.py` pass", then it runs `test_task_planning_run.py`, a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_round_planning_run.py` alone. If the task-run side of the stand-in needs a check here, state it as a property of the changed code. The Run gates phase runs the other suite.

2. **`task_9_plan.md` — a Verification bullet asks for two suites the task does not touch.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   `test_terminal_review_round.py` is the only test file in `### Targets`. The `next_entry` cases of `test_engine_run.py` are changed by Task 5, and no Work bullet edits `test_flow_walker.py`.
   **Raised against:** "`test_terminal_review_round.py`, `test_engine_run.py` and `test_flow_walker.py` pass."
   **Must hold:** no `**Verification:**` bullet of the task names a test file that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer does the Verification step "`test_terminal_review_round.py`, `test_engine_run.py` and `test_flow_walker.py` pass", then it runs two test files the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** Name `test_terminal_review_round.py` alone. The `git grep` bullet beside it and the package's typecheck already find a leftover use of a removed name.

3. **`task_11_plan.md` — the task has the implementer run eight suites to find out whether they need an edit.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   The eight files of the third target are listed "each only where it names the hand-over or the session's fixes", so a file that needs no edit is still run. A search of the eight for `R4`, `session` and a hand-over found no sentence that gives these fixes or the hand-over at `R4` to the session, so most or all of them look like files the task will not edit. This was confirmed by reading that search, not by running the suites.
   **Raised against:** "The other files: run each one, and correct what fails because of the changed order and nothing else." and "Every file in the targets passes."
   **Must hold:** the task names each suite it edits together with the edit it needs, and asks for a run of those files alone.
   **Class:** Wrong build
   **Failure:** If the implementer does the Work step "The other files: run each one", then it runs test files the unit does not edit, which the test-run rule forbids.
   **Fix:** Read the eight files now. Keep in `### Targets` only those with a passage to change, and state that change for each. Drop the others, whose failures the Run gates phase reports. Reword the Work bullet so that it starts from the named edits, and make the Verification bullet cover the edited files alone.

4. **`task_20_plan.md` — a Verification bullet names a tree guard the task neither creates nor edits.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 (*"No plan names a tree guard the task neither creates nor edits"*).
   `cli/test/commit-step-calls.test.mjs` is registered in `devscene.config.json` → `treeGuards` over `plugin/**/*.md`. It belongs to the `cli` layer, and Task 18 edits it. The unit loop selects the guard by itself.
   **Raised against:** "`cli/test/commit-step-calls.test.mjs` finds §1.6's rule unchanged"
   **Must hold:** no `**Verification:**` bullet of the task names a test file or tree guard that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer does the Verification step "`cli/test/commit-step-calls.test.mjs` finds §1.6's rule unchanged", then it runs a tree guard because the plan asks for it, which point 4 of the test-run rule forbids.
   **Fix:** State the property instead: `git diff` shows no change under `### 1.6` or in the fenced templates of `### 1.3`. In the Work bullet, say that §1.6's text is matched literally by a check, without naming the guard file.

5. **`task_3_plan.md` — a Verification bullet rests on two suites the task does not touch.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   Neither file is in `### Targets`, and whether they "need no change" can only be shown by running them.
   **Raised against:** "`test_terminal_fixes.py` and `test_loop_run.py` need no change: the default is row `UR-A`'s."
   **Must hold:** no `**Verification:**` bullet of the task names, or needs a run of, a test file that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer checks the bullet "`test_terminal_fixes.py` and `test_loop_run.py` need no change", then it runs two test files the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** State the property of the code: `FixItems.names` defaults to `names_fix`, so a caller that passes no `names` behaves as before.

6. **`task_7_plan.md` — a Verification bullet rests on a suite the task does not touch.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   `test_closing_observations.py` is not in `### Targets`.
   **Raised against:** "`test_closing_observations.py`, a task run's, needs no change."
   **Must hold:** no `**Verification:**` bullet of the task names, or needs a run of, a test file that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer checks the bullet "`test_closing_observations.py`, a task run's, needs no change", then it runs a test file the unit neither creates nor edits, which the test-run rule forbids.
   **Fix:** State the property instead: `git diff` shows no change to `host/closing_observations.py`, so a task run's entries are derived as before.

7. **`task_18_plan.md` — a `cli` task edits a `plugin` file outside its targets, to break it and put it back.** Rule sources: `.claude/context/conventions.md` → `## The layers` (*"A change whose files sit under another layer's path belongs to that layer"*) and `## The testing bar` (*"A probe that proves a check becomes a committed test"* holding the breaking input as data); `plugin/instructions/untrusted_input.md` → `## The laundering check` (a file to write outside the task's targets).
   The step breaks the `<commit_call>` row of a semi-autonomous fork under `plugin/instructions/`, records the failure in the suite's header and restores the file. No fork is in `### Targets`, and no harness contract asks for the mutation. The "Red once" note it renews is an existing habit of these suites, not a rule. `cli/test/review-files-corpus.test.mjs` shows the form that needs no such edit: each check also runs on inline bad samples it must reject.
   **Raised against:** "so redo one on a semi-autonomous fork's `<commit_call>` row, record what failed, and restore the file."
   **Must hold:** the task writes only files under `cli/` that its `### Targets` lists, and the proof that case (d) can fail is a committed case holding the violating row as data.
   **Class:** Wrong action from operative text
   **Failure:** If the implementer does the step "redo one on a semi-autonomous fork's `<commit_call>` row, record what failed, and restore the file", then it writes a file under `plugin/` that the task's targets do not list and the `cli` layer does not own.
   **Fix:** Remove the mutation and the "Red once" note. Have the task move case (d)'s row check into a function over text, and add a case that passes it an inline `<commit_call>` row carrying `--push` and one lacking the value, each of which it must reject, beside a good row it accepts.

## Should Fix
1. **`task_22_plan.md` — the departure from the layer rule rests on a run artifact.** The departure itself holds and is not a Must Fix. The two guards compare the plugin files with the lists in both directions, so splitting the deletion from the list entries leaves a registered guard failing. But `.claude/context/conventions.md` → `## Documents of record` says that a rule read off `harness-runs/` describes a run, not this project, so the cited `task_18_plan.md` licenses nothing. **Fix:** cite `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` (such a list changes in the same change as its citers) and the header of the main-checkout resolution suite (*"moves a carrier and its roster entry together, in one unit"*) in place of the earlier plan.
2. **`task_15_plan.md` — an edited file is missing from the targets.** The last Work bullet corrects the header of `devscene-flow-host/tests/test_terminal_tests_takeover.py`, and the Verification runs it, but `### Targets` lists only `test_terminal_round_tests_takeover.py`. **Fix:** add the file to `### Targets`, for its header alone.
