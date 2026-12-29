### Task 14 — Hold the new graph to its documents

**Goal:** The suite that holds every graph to the plugin's text and to the flow host's functions holds `task_interactive_tests` too, and the graph has its place in the task engine's table.

**Depends on:** Task 1's heading, Task 2's graph, Task 11's functions, exported as `TEST_ROUND_FUNCTIONS`, the table from each function's name to its step-mode outcome.

**Where this task stops.** Task 15 gives the new row its runner. Until it has one, a task drive that reaches the row is a `ValueError`, so the two tasks land one after the other.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`

**Work:**

- [ ] `phases.py`: `INTERACTIVE_TESTS_PHASE`, flow `task_interactive_tests`, entry `E`, narration `[tests-drive] `, between the skeptic review and the Run gates row of the task engine. The docstring no longer names `E` among the ids with no row; `R4` stays there.
- [ ] `core_agreement.py`: the flow's `CORE_FOR_FLOW` row, naming the orchestration core, and its `_FUNCTION_TABLES` entry. Check 14 owes `commit_test_pass`, `commit_test_findings` and `tick_interactive_tests` a `landed_wrong` park, `commit_test_pass` at both of its nodes, `commit_pass` and `commit_open_pass`.
- [ ] A new check, `tests-round-cap`, for this flow only: the number of failed rounds from which the user is asked equals the value of `MAX_QA_ROUNDS` in the core's `### E.4 Re-test`, and `resolve`'s `round_cap` edge is a stop with that reason. A core that states no value is a finding.
- [ ] `test_core_agreement.py`: the graph's load, and one planted violation for each part of the new check. `test_phases.py`: the new row, and that the task engine has no id without a row but the screen's.

**Verification:**

- `core_agreement_violations` answers nothing for the shipped graph.
- The engine's digest covers the new graph, because `table_graph_files` lists every row. A headless and a typed drive of one branch compute the same digest.
