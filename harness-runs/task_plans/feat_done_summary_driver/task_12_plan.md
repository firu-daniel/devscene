### Task 12 — Hold the run-complete graph to its function table in the core agreement checks

**Goal:** Register the `task_run_complete` flow in the flow host's core agreement checks, so check 11 `function-bound` holds the shipped graph to `RUN_COMPLETE_FUNCTIONS`, check 12 holds its failure edges, and check 15 `phase-table` can accept the row Task 14 adds. Load the graph in the agreement suite through GraphScene's schema and static checks.

**Depends on:**
- **Task 2**: the graph `cli/templates/scripts/flows/task_run_complete.graph.json`, flow `task_run_complete`, function nodes `check`, `write`, `commit` and `tick`, each routing `error` to `<ask>` resuming at itself. The `tick` node (function `tick_run_complete`) also routes `landed_wrong` to `<ask>` resuming at `tick`; the terminal node is `complete_end`.
- **Task 10**: `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS`, keyed by `check_run_complete`, `write_run_summary`, `commit_run_summary` and `tick_run_complete`, and the function-name constants `CHECK_RUN_COMPLETE`, `WRITE_RUN_SUMMARY`, `COMMIT_RUN_SUMMARY` and `TICK_RUN_COMPLETE` holding those names. This task imports `RUN_COMPLETE_FUNCTIONS` and `TICK_RUN_COMPLETE`; `COMMIT_RUN_SUMMARY` it names only in the docstring.

**Story-wide facts this task acts on.**
- Check 15 requires every phase-table row's flow to be a key of `CORE_FOR_FLOW` with a graph in the mapping it is handed, so this registration must land before the row joins `PHASE_TABLES` (Task 14).
- The flow's core is `plugin/instructions/plan_orchestration_instructions_autonomous.md`, whose `## Override L — the run summary file (autonomous fork only)` owns the step the row walks. Its checks 6, 7 and 10 run only on dispatch nodes and counters, which this graph has none of.
- The layer's required set for a function node in a shipped graph includes, for a commit or push function, its park edges held by check 14 `function-park-resumes` (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A function node in a shipped graph*). `tick_run_complete` is a commit function (a `tick_entry` ledger-flip commit), so it owes a `LANDED_WRONG_OUTCOME` edge, as `TICK_STATISTICS`, `TICK_OBSERVATIONS` and `TICK_CLARIFICATION_DIGEST` do. `commit_run_summary` owes none: a refused or wrong commit there is `not_committed`, which goes to the tick, as with `COMMIT_CLARIFICATION_DIGEST`.
- Every task's commit leaves every test passing that its change affects. Task 14 adds the row to the table, and must then change no expectation in `tests/test_core_agreement.py`, so this task already adds the run-complete graph to every graph mapping that suite builds.

### Targets

- `devscene-flow-host/tests/core_agreement.py`: the flow constant, `CORE_FOR_FLOW`, `_FUNCTION_TABLES`, `_OWED_PARK` and the module docstring (its opening list of graphs, check 11's list of tables and check 14's bullet).
- `devscene-flow-host/tests/test_core_agreement.py`: the graph's load, the mappings, and a check-14 negative case.

**Work:**

- [ ] `core_agreement.py`:
  - Add `RUN_COMPLETE_FLOW: Final = "task_run_complete"` after `CLARIFICATION_DIGEST_FLOW`.
  - Add `RUN_COMPLETE_FLOW: "plugin/instructions/plan_orchestration_instructions_autonomous.md"` to `CORE_FOR_FLOW` and `RUN_COMPLETE_FLOW: RUN_COMPLETE_FUNCTIONS` to `_FUNCTION_TABLES`, importing the table from `host/run_complete_step.py`.
  - Extend the module docstring's opening list of graphs and check 11's list of tables with the run-complete graph and `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS`.
- [ ] `core_agreement.py` → check 14:
  - Add `TICK_RUN_COMPLETE: LANDED_WRONG_OUTCOME` to `_OWED_PARK` after `TICK_CLARIFICATION_DIGEST`, importing `TICK_RUN_COMPLETE` from `host/run_complete_step.py` beside `RUN_COMPLETE_FUNCTIONS`.
  - In the module docstring's check-14 bullet, add *"or `host/run_complete_step.py` → `TICK_RUN_COMPLETE`"* after `TICK_CLARIFICATION_DIGEST` in the list owing a `LANDED_WRONG_OUTCOME` edge, and add `COMMIT_RUN_SUMMARY` to the list that owes none (*"`COMMIT_STATISTICS`, `COMMIT_OBSERVATIONS`, `COMMIT_CLARIFICATION_DIGEST` and `COMMIT_RUN_SUMMARY` owe none"*), the reason sentence unchanged.
- [ ] `test_core_agreement.py`:
  - Add `_COMPLETE_GRAPH = _FLOWS / "task_run_complete.graph.json"` beside `_DIGEST_GRAPH`, and a `_complete_json()` helper shaped like `_digest_json`.
  - Add `test_a_run_complete_tick_that_landed_wrong_routed_to_a_node_is_found`, shaped like `test_a_digest_tick_that_landed_wrong_routed_to_a_node_is_found`: set `graph["nodes"]["tick"]["outcomes"]["landed_wrong"]` to `{"to": "complete_end"}` and assert exactly one `Violation("nodes.tick.outcomes.landed_wrong", "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an interrupt binding")`, written as literals.
  - Add `"task_run_complete": load_graph_file(_COMPLETE_GRAPH)` to every mapping of graphs the suite builds that holds `"task_clarification_digest"`: the shared one and the check-15 cases.
  - Extend the header's list of graphs it holds.
- [ ] `test_core_agreement.py`: if the suite has a case asserting each shipped graph yields no violation, make sure the run-complete graph is among them. Otherwise add one, `test_the_run_complete_graph_agrees_with_its_function_table`, asserting `core_agreement_violations` over it is empty.
- [ ] Do **not** edit the check-15 case that expects `"phase-table: flow 'task_clarification_digest' has no graph to check"` beyond adding the new graph to its mapping. Its expected findings stay the same, because the row is not yet in the table.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
