### Task 14 — Hold the new graph to its documents

**Goal:** The suite that holds every graph to the plugin's text and to the flow host's functions holds `task_interactive_tests` too, and the graph has its place in the task engine's table.

**Depends on:** Task 1's heading, Task 2's graph, Task 11's functions, exported as `TEST_ROUND_FUNCTIONS`, the table from each function's name to its step-mode outcome.

**Where this task stops.** Task 15 gives the new row its runner. Until it has one, a task drive that reaches the row is a `ValueError`, so the two tasks land one after the other. The three `test_run_driver_*.py` suites below therefore pass only once Task 15 has landed. Two more files list the task engine's flows by hand and are brought in line by the tasks that own them: `tests/test_terminal_task_run.py` (`_HASHED_FLOWS`) by Task 16 and `tests/task_planning_run.py` (`_RUN_FLOWS`) by Task 18.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`
- `devscene-flow-host/tests/test_run_driver_control.py`
- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] `phases.py`: `INTERACTIVE_TESTS_PHASE`, flow `task_interactive_tests`, entry `E`, narration `[tests-drive] `, between the skeptic review and the Run gates row of the task engine. The docstring no longer names `E` among the ids with no row; `R4` stays there.
- [ ] `core_agreement.py`: the flow's `CORE_FOR_FLOW` row, naming the orchestration core, and its `_FUNCTION_TABLES` entry. Check 14 owes `commit_test_pass`, `commit_test_findings` and `tick_interactive_tests` a `landed_wrong` park, `commit_test_pass` at both of its nodes, `commit_pass` and `commit_open_pass`.
- [ ] A new check, `tests-round-cap`, for this flow only: the number of failed rounds from which the user is asked equals the value of `MAX_QA_ROUNDS` in the core's `### E.4 Re-test`, and `resolve`'s `round_cap` edge is a stop with that reason. A core that states no value is a finding.
- [ ] `test_core_agreement.py`: the graph's load, and one planted violation for each part of the new check. `test_phases.py`: the new row, and that the task engine has no id without a row but the screen's.
- [ ] The suites that state the engine's flows as literals: `task_interactive_tests` goes between `task_skeptic_review` and `task_run_gates` in `_RUN_FLOWS` of the three `test_run_driver_*.py` suites and in `_TASK_WALKS` of `test_terminal_round_starts.py`. The line `[run-drive] phase task_interactive_tests: resolved` goes between the lines of the same two flows in each whole-log expectation, two in `test_run_driver_command.py` and one in `test_run_driver_walk.py`. Change these expectations and add no case.

**Verification:**

- `core_agreement_violations` answers nothing for the shipped graph.
- The engine's digest covers the new graph, because `table_graph_files` lists every row. A headless and a typed drive of one branch compute the same digest.
- `grep -rnA1 '"task_skeptic_review",$' devscene-flow-host/tests` shows `"task_interactive_tests",` as the next line everywhere but in the two files left to Tasks 16 and 18.

**Deviations from plan:**

- The three `test_run_driver_*.py` suites were run and are not green: 17 of 78 cases fail (5 in `test_run_driver_command.py`, 6 in `test_run_driver_walk.py`, 6 in `test_run_driver_control.py`). The drives stop with `no runner for phase 'task_interactive_tests'`, the state `**Where this task stops.**` describes. Their new expectations are therefore unproven until Task 15 adds the runner.
- Evidence downgrade: that a headless and a typed drive of one branch compute the same digest rests on reading, not on a run. `commands/run_driver.py` and `commands/terminal_run.py` both pass `table_graph_files(<flows>, setup + table)`, and `test_phases.py` proves that this lists the new graph.
- Beyond the cases the plan names, `test_core_agreement.py` has one parametrized case for the `landed_wrong` park of `commit_pass`, `commit_open_pass`, `commit_findings` and `tick`, because no other case proves the new rows of check 14.
