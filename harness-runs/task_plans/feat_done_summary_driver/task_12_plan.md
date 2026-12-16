### Task 12 — Hold the run-complete graph to its function table in the core agreement checks

**Goal:** Register the `task_run_complete` flow in the flow host's core agreement checks, so check 11 `function-bound` holds the shipped graph to `RUN_COMPLETE_FUNCTIONS`, check 12 holds its failure edges, and check 15 `phase-table` can accept the row Task 14 adds. Load the graph in the agreement suite through GraphScene's schema and static checks.

**Depends on:**
- **Task 2**: the graph `cli/templates/scripts/flows/task_run_complete.graph.json`, flow `task_run_complete`, function nodes `check`, `write`, `commit` and `tick`, each routing `error` to `<ask>` resuming at itself.
- **Task 10**: `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS`, keyed by `check_run_complete`, `write_run_summary`, `commit_run_summary` and `tick_run_complete`.

**Story-wide facts this task acts on.**
- Check 15 requires every phase-table row's flow to be a key of `CORE_FOR_FLOW` with a graph in the mapping it is handed, so this registration must land before the row joins `PHASE_TABLES` (Task 14).
- The flow's core is `plugin/instructions/plan_orchestration_instructions_autonomous.md`, whose `## Override L — the run summary file (autonomous fork only)` owns the step the row walks. Its checks 6, 7 and 10 run only on dispatch nodes and counters, which this graph has none of.
- Every task's commit leaves every test passing that its change affects. Task 14 adds the row to the table, and must then change no expectation in `tests/test_core_agreement.py`, so this task already adds the run-complete graph to every graph mapping that suite builds.

### Targets

- `devscene-flow-host/tests/core_agreement.py`: the flow constant, `CORE_FOR_FLOW`, `_FUNCTION_TABLES` and the module docstring.
- `devscene-flow-host/tests/test_core_agreement.py`: the graph's load and the mappings.

**Work:**

- [ ] `core_agreement.py`:
  - Add `RUN_COMPLETE_FLOW: Final = "task_run_complete"` after `CLARIFICATION_DIGEST_FLOW`.
  - Add `RUN_COMPLETE_FLOW: "plugin/instructions/plan_orchestration_instructions_autonomous.md"` to `CORE_FOR_FLOW` and `RUN_COMPLETE_FLOW: RUN_COMPLETE_FUNCTIONS` to `_FUNCTION_TABLES`, importing the table from `host/run_complete_step.py`.
  - Extend the module docstring's opening list of graphs and check 11's list of tables with the run-complete graph and `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS`.
- [ ] `test_core_agreement.py`:
  - Add `_COMPLETE_GRAPH = _FLOWS / "task_run_complete.graph.json"` beside `_DIGEST_GRAPH`.
  - Add `"task_run_complete": load_graph_file(_COMPLETE_GRAPH)` to every mapping of graphs the suite builds that holds `"task_clarification_digest"`: the shared one and the check-15 cases.
  - Extend the header's list of graphs it holds.
- [ ] `test_core_agreement.py`: if the suite has a case asserting each shipped graph yields no violation, make sure the run-complete graph is among them. Otherwise add one, `test_the_run_complete_graph_agrees_with_its_function_table`, asserting `core_agreement_violations` over it is empty.
- [ ] Do **not** edit the check-15 case that expects `"phase-table: flow 'task_clarification_digest' has no graph to check"` beyond adding the new graph to its mapping. Its expected findings stay the same, because the row is not yet in the table.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
