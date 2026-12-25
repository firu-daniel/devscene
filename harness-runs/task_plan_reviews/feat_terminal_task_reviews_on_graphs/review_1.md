# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_20_plan.md` — one paragraph of `docs/watcher.md` that this branch makes false is in no bullet.** The `docs/watcher.md` bullet names the script-table rows alone. The paragraph **Where it runs, by execution mode.** also says that a task run typed in a terminal "does the same until every task of its plan is committed, over the setup, planning and implementation graphs. Its session takes the rest from its own instructions, the reviews first". It describes and gives no step, so nothing fails, but the task's `**Verification:**` would not catch it. Name the paragraph in that bullet, with the pointer to the new section of `docs/flow-graph-walker.md`.
2. **`task_9_plan.md` / `task_7_plan.md` — a test docstring becomes false.** `devscene-flow-host/tests/test_terminal_implementation_interruptions.py` lists under *"Deliberately not covered"* "A headless run taken up by a headless one, which does not take back a tick no commit holds." Task 7 changes that behaviour, and Task 9's docstring edit covers only where the runs end. Add the sentence to Task 9's last `**Work:**` bullet, pointing at the suite of Task 11 that covers the case.
3. **`task_19_plan.md` — a `general` task deletes a file under `plugin/`.** `.claude/context/conventions.md` → `## The layers` gives such a file to the `plugin` layer. No wrong result follows: the lists in `docs/instruction-files.md` are held to the plugin files by registered checks, so the deletion and its list entries have to land together. Name `cli/test/main-repo-resolution-corpus.test.mjs` and `cli/test/agent-return-schemas.test.mjs` in **Why one task holds both files.**, so a reviewer can check the reason.
4. **`task_8_plan.md` — the suites left red until Task 9 are not named.** **Where this task stops.** says "The suites over `tests/task_planning_run.py`". List the six file names Task 9 targets, so the implementer can tell an expected failure from a new one.
