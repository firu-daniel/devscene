# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_9_plan.md` — the new table row breaks a test file the task does not target**
   Adding the third row to `PHASE_TABLES["user_review"]` changes what `phase_table_violations` returns by default. In `devscene-flow-host/tests/test_core_agreement.py`, three existing cases then fail. `test_a_row_with_no_graph_is_found` asserts the exact list and has no `tables.user_review[2]` entry. `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` pass hand-written graph mappings without `user_review_ui_test_plan`, so each gains a "has no graph to check" finding. Task 9 neither targets nor runs this file. Task 8 edits it, but lands before the row exists and names only `_real_graphs`, so it cannot hold the first expectation.
   **Raised against:** "`devscene-flow-host/tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_run_driver_command.py`, `tests/fix_item_drive_run.py`, `tests/test_user_review_setup_drive.py`"
   **Must hold:** the task that adds the row to `PHASE_TABLES` also targets, updates and runs every existing test whose expectation the row changes, `tests/test_core_agreement.py` included.
   **Class:** Wrong build
   **Failure:** If the implementer adds the third `user_review` row as Task 9 states, then `test_a_row_with_no_graph_is_found`, `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` fail, and no task updates them for the row.
   **Fix:** In `task_9_plan.md`, add `tests/test_core_agreement.py` to `### Targets` and to the `**Verification:**` runs. In the suites bullet, name the three cases: the first gains the `tables.user_review[2]` finding, and the other two mappings gain the new graph.

2. **`task_10_plan.md` — the verification runs a test file the task neither creates nor edits**
   `tests/test_user_review_fixes_drive.py` is not in `### Targets`. Editing its fixture module does not make it the task's own test file.
   **Raised against:** "and so does `tests/test_user_review_fixes_drive.py`, whose fixture this task edits, run the same way."
   **Must hold:** every test run the task asks for names a test file in its own `### Targets`.
   **Class:** Wrong build
   **Failure:** If the implementer follows this `**Verification:**` bullet, then it runs `tests/test_user_review_fixes_drive.py`, a run `unit_loop_core.md` → `## The test-run rule` points 1 and 4 forbid.
   **Fix:** In `task_10_plan.md`, drop the `tests/test_user_review_fixes_drive.py` run. State instead, as a property, that `FixItemRun`'s new parameter defaults to today's planted round, so its existing callers are unchanged. The Run gates phase runs that suite.

3. **`task_6_plan.md` — the raiser of a failed call's park is not stated**
   The task fixes the raiser of the questions and not-done parks only, and says the `<ask>` park "is" `function_failure_park`'s. That function returns `raised_by=node.id`, the bare node id, and `run_exits.py` writes it bare. Task 2's `read_update_pairs` and `read_open_update_parks` keep only questions whose origin opens `<flow> `, Task 7 takes its open parks and its `consumed` function-node pairs from them, and Task 13 tells the engine session that the parks open `Raised by: user_review_ui_test_plan <node>`.
   **Raised against:** "`<ask>` is `host/call_failures.py` → `function_failure_park`'s"
   **Must hold:** the file that writes the parks states the exact `Raised by:` origin of every park, a failed call's included, as `user_review_ui_test_plan <node>`, the form its readers match.
   **Class:** Wrong build
   **Failure:** If the implementer writes the `<ask>` park with the raiser `function_failure_park` returns, then its line reads `Raised by: commit_update (script-driven planning)`, `read_open_update_parks` and `read_update_pairs` never return it, and its answer is never printed as consumed.
   **Fix:** In `task_6_plan.md`, state that the `<ask>` park takes its title and body from `function_failure_park` and is raised by `user_review_ui_test_plan <node>`, the function node's id, because the readers of Task 2 match the flow name. Add that line to the suite's whole-text assertions.

## Should Fix
1. **`task_11_plan.md` — the STOP case can contradict the design.** GraphScene reads STOP only before a step. A writer that returns after the STOP file appears is recorded, and the next drive commits its update without starting the writer. State that the STOP case uses a writer run that did not deliver, or add the returned-then-stopped case with its own expectation.
2. **`task_9_plan.md` — a module docstring goes stale.** `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` lists every row's narration prefix, `[fixes-drive] ` the last for the `user_review` engine. Add `[uitests-drive] ` there.
3. **`task_12_plan.md` — two more README lists name every row's prefix.** The `--log` row of the command's argument table and the list of what the driver writes beside the log both need `[uitests-drive] `.
4. **Story index, `## Scope register` — one changed file has no row.** Task 13 changes `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a), and no derivation entry reaches it. Widen entry A with `user_review_fixes. origin` (its text reads "of any `user_review_fixes` origin") and add the `change` row, Task 13.
5. **Story index, derivation entry C — `\bRU\b` matches nothing with `git grep -E` on macOS.** Run alone there it prints no file, while `git grep -lw RU` prints several. Every file the second form prints inside the entry's scope is already a row, so no site is missing. Replace the alternative with a form that works on both platforms, such as a separate `git grep -lw "RU"` entry.

## Incidental findings (not gating)
None.
