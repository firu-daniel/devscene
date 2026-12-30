# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`README.md` links to an instruction file this plan deletes, and no task changes the link** — `task_22_plan.md`, with register row 26 of the story index.
   Derivation entry A reaches `README.md`. Its paragraph that opens "**The improvement ledger counts the harness's own defects, and no agent reads it.**" says that the entry categories are in `plugin/instructions/improvement_observations_instructions.md` → `## The entry format`, as a link. Task 22 deletes that file. Row 26 gives `README.md` the disposition `no-change`, with the reason that it says "that the tests exist and what a person types", which is not true of this passage. The search in Task 22's verification leaves the root documents out, so it would not show the link. The other places that name either deleted file are changed by a task, are conventions documents, or are dated records (`docs/sandbox-verification.md`, `docs/typecheck-key-decision.md`, older sections of `docs/flow-graph-walker.md`, the research folders).
   **Raised against:** "| 26 | `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | say that the tests exist and what a person types |"
   **Must hold:** Once the two instruction files are deleted, no link in `README.md` points at either, and the register gives `README.md` the disposition `change` with its owning task.
   **Class:** Broken contract
   **Failure:** If an adopter follows the entry-categories link in `README.md` after Task 22 lands, then it resolves to no file.
   **Fix:** In `task_22_plan.md`, add `README.md` to `### Targets`. In the deletion bullet, have the link point at `cli/templates/state-dir/improvement_observations/README.md`, which holds the entry format after Task 17 and which the same paragraph already links to. Add `README.md` and `ARCHITECTURE.md` to the paths of the verification's `git grep` for the two file names. In the story index, split row 26: `README.md` is `change`, Task 22; `ARCHITECTURE.md` stays `no-change`.

2. **A headless run that stops between marking `R4` and restoring loses track of the half-made fix** — `task_6_plan.md`.
   The task has `unfinished_test_round_fix` answer `False` once `R4` is marked in `HEAD`, "because the start that set it already restored". The start restores nothing. In `cli/templates/scripts/flows/user_review_setup.graph.json`, `write_ledger` marks `R4` `[-]` and `commit_ledger` commits it, and then come the screen and `check_tree`. The run copy is restored only later, in the Run gates row: `host/review_gates_run.py` → `start_round_fixes` → `host/loop_run.py` → `start_fix_drive`, when `fix_unfinished` holds. The task's own **Why** says so too: "the Run gates row then restores the run copy first". A drive can end in between: the screen parks, a held push parks after the setup row (`engine_run.py` → `_run_setup_rows` → `_raise_on_held_push`), or the process is killed. The next headless drive then finds `R4` at `[-]` in `HEAD`, gets `False`, and has neither `WHOLE_TREE` nor `fix_unfinished`. Confirmed by reading; not run.
   **Raised against:** "that a mark at `R4` in `HEAD` ends the question, because the start that set it already restored."
   **Must hold:** A headless drive puts a started fix of the interactive tests back before its gates also when an earlier headless drive committed the mark at `R4` and ended before it restored. Once the files are restored, a later drive no longer drops a person's edit because of that fix.
   **Class:** Wrong build
   **Failure:** If a headless drive commits `R4` as `[-]` and is stopped before its Run gates row, then the next headless drive's `check_tree` parks on the tracked files the interrupted implementer changed, and a new file it left goes into the next test fix's commit.
   **Fix:** In `task_6_plan.md`, drop the rule that a mark at `R4` ends the question. Name a sign that lasts until the restore has happened: for example `OpenFixStore`'s record naming an open finding of the round's last failed list, whether `R4` is open or `[-]`, with that record cleared, under `RefusalStore`'s lock, once the Run gates row has restored for it. Name the module that clears it in `### Targets`. Replace the test "`R4` marked in `HEAD`" with two: the mark committed and nothing restored yet, which answers `True`, and the drive after the restore, which answers `False`. Correct the docstring rule to match.

3. **The verification asks for a run of a test file the task does not edit** — `task_8_plan.md`.
   The targets are `terminal_docs_run.py`, `round_planning_run.py` and `test_round_planning_run.py`. `test_task_planning_run.py` is neither created nor edited here, and `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4 forbid a plan to name it for a run.
   **Raised against:** "`test_round_planning_run.py` and `test_task_planning_run.py` pass."
   **Must hold:** The verification names for a run only test files this task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the first Verification bullet of Task 8, then it runs `test_task_planning_run.py`, a test run the unit loop forbids.
   **Fix:** In `task_8_plan.md`, cut the bullet down to `test_round_planning_run.py`. The Run gates run the other file.

4. **The verification asks for runs of two test files the task does not edit** — `task_9_plan.md`.
   The only test file among the targets is `test_terminal_review_round.py`. `test_engine_run.py` is Task 5's, and `test_flow_walker.py` is no task's.
   **Raised against:** "`test_terminal_review_round.py`, `test_engine_run.py` and `test_flow_walker.py` pass."
   **Must hold:** The verification names for a run only test files this task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the first Verification bullet of Task 9, then it runs `test_engine_run.py` and `test_flow_walker.py`, two test runs the unit loop forbids.
   **Fix:** In `task_9_plan.md`, cut the bullet down to `test_terminal_review_round.py`. The typecheck, which is allowed, finds a use of the removed field that is left over.

5. **The task has eight suites run to find out whether they need an edit** — `task_11_plan.md`.
   The third target lists eight files, "each only where it names the hand-over or the session's fixes", and the second Work bullet has every one run. A search of the eight for `R4`, for a session that fixes or commits, and for a hand-over finds only passages on a round with no interactive test open, whose `R4` the run ticks by itself. None gives these fixes or a hand-over to the session. So the task would run files it does not edit.
   **Raised against:** "The other files: run each one, and correct what fails because of the changed order and nothing else."
   **Must hold:** The task names the files it edits and what changes in each, and asks for no run of any other test file.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the second Work bullet of Task 11, then it runs suites it neither creates nor edits, which the unit loop forbids.
   **Fix:** In `task_11_plan.md`, keep in `### Targets` only the files that need an edit, each with the passage or literal to change, found by reading or searching. Remove the others and the instruction to run each one. Have the first Verification bullet name the edited files alone. The Run gates find any other failure.

6. **A file the task edits is missing from its targets** — `task_15_plan.md`.
   The last Work bullet corrects a line in the header of `test_terminal_tests_takeover.py`, and the first Verification bullet runs that file, but `### Targets` lists `test_terminal_round_tests_takeover.py` alone.
   **Raised against:** "Bring the header in line, and correct the last bullet of `test_terminal_tests_takeover.py`'s *"Deliberately not covered"*"
   **Must hold:** `### Targets` names every file the task edits.
   **Class:** Broken contract
   **Failure:** If the implementer edits `test_terminal_tests_takeover.py` as the last Work bullet states, then the task changes a file its `### Targets` list does not hold.
   **Fix:** In `task_15_plan.md`, add `devscene-flow-host/tests/test_terminal_tests_takeover.py` — the docstring only — to `### Targets`.

7. **The verification names a registered tree guard the task does not edit** — `task_20_plan.md`.
   `test/commit-step-calls.test.mjs` is a `treeGuards` entry over `plugin/**/*.md`, and Task 20 neither creates nor edits it. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids a plan to name such a guard. Point 7 selects it for this task by itself.
   **Raised against:** "`cli/test/commit-step-calls.test.mjs` finds §1.6's rule unchanged, and the fenced templates of `### 1.3` are unchanged in `git diff`."
   **Must hold:** No Verification bullet names a tree guard this task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the last Verification bullet of Task 20, then it runs `commit-step-calls.test.mjs` as the plan's own check, a run the unit loop does not let a plan ask for.
   **Fix:** In `task_20_plan.md`, word the bullet over the text alone: `git diff` shows no change in `### 1.6`, but for a sentence that names a session's fork, and none in the fenced templates of `### 1.3`.

## Should Fix
1. **Task 18 removes a constant that a case it keeps still uses** — `task_18_plan.md`. In `commit-step-calls.test.mjs`, case (d) asserts that no semi-autonomous fork's row carries `PUSHED`. With `PUSHED` removed as the first Work bullet says, case (d) fails with a `ReferenceError`. Keep the constant, or say how case (d) states the `--push` value instead.

## Nice to Have
1. **The new graph could be held to the canonical loop** — `task_4_plan.md`. `tests/entry_loop_graph.py` already builds the `limited` variant with `review` and without `closes_row`, which is the shape of the new graph, and `test_entry_loop_graph.py` holds `user_review_fixes.graph.json` to its own variant. One case there would keep the new graph from drifting from the loop.
