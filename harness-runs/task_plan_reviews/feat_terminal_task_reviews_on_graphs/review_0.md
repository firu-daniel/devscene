# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the reworded causes break a suite no task may repair** — `task_5_plan.md`, with `task_9_plan.md`
   Task 5 rewords every cause in `host/terminal_loop.py` that says "story index" or "the task's". Those are `INDEX_CHANGED_CAUSE`, `UNDO_SHARED_CAUSE` and `COMMIT_SHARED_CAUSE`. `devscene-flow-host/tests/test_terminal_implementation_users_changes.py` asserts all three as literals: *"goes into the task's commit."*, *"the story index {STORY} has changes that no commit holds. Commit it, then answer."* and *"Take the task's part out, then answer."*. That file is not in Task 5's `### Targets`. Task 9 does edit it, but its `**Verification:**` limits the diff to *"the end of a run alone: the last action, and the entry it named"*, and it does not mention the new wording.
   **Raised against:** "a cause that says "story index" or "the task's" is reworded to fit both"
   **Must hold:** every test that asserts a cause Task 5 rewords is updated by a task whose file names that change, and no other task's text forbids it.
   **Class:** Wrong build
   **Failure:** If the implementer rewords the three causes as Task 5 says and then keeps Task 9's diff to the end of a run, then the assertions on those causes in `test_terminal_implementation_users_changes.py` fail and the suite stays red.
   **Fix:** In `task_5_plan.md`, add `devscene-flow-host/tests/test_terminal_implementation_users_changes.py` to `### Targets`, and say in the `**Verification:**` list that only its literals of the reworded causes change. State the new wording of each cause there, so both suites assert the same text.

2. **`task_3_plan.md` — the new constructor breaks a call in a test file the task does not target** — `task_3_plan.md`
   Task 3 makes `row` a required positional argument of `TaskFiles`. `devscene-flow-host/tests/test_terminal_loop.py` → `test_a_check_that_raises_is_the_calls_failure_and_names_no_machine_path` builds `TaskFiles(run.root, "state", "feat_x", walker, resumes=False)`. Task 3 targets `test_task_files.py` alone among the tests, and names the constructor's new argument only for that file's cases. `mypy` `strict` covers `tests`, so the type check fails too, and every unit runs it.
   **Raised against:** "`TaskFiles(repo_root, state_dir, branch, walker, row, *, resumes)` takes the `LoopRow`."
   **Must hold:** the task that changes the constructor's signature also updates every existing call of it, in source and in tests.
   **Class:** Wrong build
   **Failure:** If the implementer changes the constructor within Task 3's `### Targets`, then the call in `test_terminal_loop.py` raises a `TypeError` and the unit's type check fails on a missing argument.
   **Fix:** In `task_3_plan.md`, add `devscene-flow-host/tests/test_terminal_loop.py` to `### Targets`, limited to passing `TASK_ROW` in that one `TaskFiles(…)` call.

## Should Fix
1. **`task_19_plan.md` — a `general` task deletes a file under `plugin/`.** `.claude/context/conventions.md` → `## The layers` gives a file under another layer's path to that layer. Not a Must Fix, because no wrong result follows: `cli/test/main-repo-resolution-corpus.test.mjs` and `cli/test/agent-return-schemas.test.mjs` each hold a list in `docs/instruction-files.md` equal to the plugin files, so splitting the deletion from its list entries leaves a registered guard red, and the catch-all implementer reads every layer's conventions. Name those two tests in the task's **Why one task holds both files.** paragraph, so its reviewer can check the reason.
2. **`task_8_plan.md` — six suites are red between Tasks 8 and 9.** The task says so and Task 9 repairs them, so the finished branch is right. List the six file names in Task 8's **Where this task stops.**, so its implementer can tell an expected failure from a new one.
3. **`task_7_plan.md` / `task_9_plan.md` — a docstring becomes false.** `test_terminal_implementation_interruptions.py` lists under *"Deliberately not covered"* "A headless run taken up by a headless one, which does not take back a tick no commit holds." Task 7 changes that behaviour, and Task 9's docstring edit names only where the runs end. Add the sentence to Task 9's last `**Work:**` bullet.
