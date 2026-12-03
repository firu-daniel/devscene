### Task 6 — Hold the setup graph to core agreement and the phase-table check

**Goal:** Make the dev-time agreement checks cover the new flow. `task_setup` gets its `CORE_FOR_FLOW` row. Check 11 `function-bound` holds each flow to its own function table. Check 14 `function-park-resumes` owes the setup node's `missing` park. Check 15 `phase-table` covers `SETUP_TABLES`. `test_core_agreement.py` loads the real setup graph, so checks 4–7 run on it rather than never.

**Depends on:**
- Task 1, which ships `cli/templates/scripts/flows/task_setup.graph.json` (flow `task_setup`). It has two nodes. The one function node, `check_task_prompt`, routes `present` → `{ "to": "setup_done" }`, and `missing` and `error` each to `{ "binding": "<ask>", "resume": "check_task_prompt" }`. The terminal node `setup_done` takes the `end` binding `<setup_done>`. It carries no ledger edge, no dispatch node, no round node and an empty `counters`.
- Task 5, which exports `CHECK_TASK_PROMPT`, `MISSING_OUTCOME` and `SETUP_FUNCTIONS` from `devscene_flow_host.host.setup_functions`, and `SETUP_TABLES` from `devscene_flow_host.host.phases`.

**Where this task stops.** The changes are tests-only, the harness's own dev-time check. No `src/` module changes, and running the graph is Tasks 7 and 8's.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `core_agreement.py`, the tables:
  - **`CORE_FOR_FLOW`** gains `"task_setup": "plugin/commands/branch-start-plan-autonomous.md"`, the document whose steps 1–4 the setup graph moves.
  - **`_FUNCTION_TABLES`** is a new `Mapping[str, Mapping[str, str]]`: `{"task_plan_writing": FUNCTIONS, "task_setup": SETUP_FUNCTIONS}`. Check 11 reads the graph's own flow's table, and a flow with no table makes every function node a finding, reported as today.
  - **`_OWED_PARK`** gains `CHECK_TASK_PROMPT: MISSING_OUTCOME`. A setup node whose `missing` is missing, routed to a node, bound to a stop, or resuming elsewhere is found by check 14 (`harness-runs/lessons.md` → `## Tests and tree guards`, "fails when the guarded outcome routes anywhere else or is missing").
  - **The module docstring** states these three changes in each check's own entry.
- [ ] `core_agreement.py`, the core checks. Run checks 6 and 7 only on a graph that has something to compare:
  - **Check 6 `findings-folder-in-core`** runs, its refusal included, only when the graph has a `DispatchNode` with a `findingsFolder` or a `RoundNode` with a `revisionNote`.
  - **Check 7 `cap-matches-core`** runs only when the graph has a `RoundNode` declaring `writer` (a review loop) or a non-empty `counters`.

  The planning graph has both, so its findings are unchanged. Add the gating to the docstring as each check's own clause. This mirrors GraphScene's own rule that a review-loop rule runs only where a graph declares a review loop (`.claude/context/graphscene.md` → `## The walk`).
- [ ] `core_agreement.py`, check 15. `phase_table_violations(repo_root, graphs, *, tables=PHASE_TABLES, setup_tables=SETUP_TABLES)` also checks, for each engine of `setup_tables` in key order and each row in order, reporting at `setup.<engine>[<i>]`:
  - the engine is a key of `tables`;
  - the row's `flow` is in `CORE_FOR_FLOW`;
  - the row has a graph in the mapping passed in;
  - the row owns no entry (`setup.<engine>[<i>].entries[<j>]`: `phase-table: setup row '<flow>' owns ledger id '<id>'`);
  - its graph routes no `RouteEdge.ledger`, reusing `_row_route_violations`' wording at the `setup.` path.

  Extend the check-15 docstring entry.
- [ ] `test_core_agreement.py`, the real-tree cases:
  - **`_SETUP_GRAPH`** is a new constant: `cli/templates/scripts/flows/task_setup.graph.json`.
  - **The setup graph agrees.** `test_the_real_setup_graph_agrees_with_the_real_documents` asserts `core_agreement_violations(load_graph_file(_SETUP_GRAPH), _REPO_ROOT) == []`.
  - **`_real_graphs()`** returns both flows, so the existing real-table case covers `SETUP_TABLES`.
  - **The header** drops its *"Deliberately not covered: Any flow other than `task_plan_writing`"* line and names the setup graph.
- [ ] `test_core_agreement.py`, the planted cases. One case per new clause, each loading a one-change mutant of the setup graph's JSON through `load_graph` and asserting the exact `Violation` list as literals. Every mutant starts from Task 1's two-node graph, keeping the terminal node `setup_done` and the `present` → `{ "to": "setup_done" }` edge, so its one change is the only thing the loader and the checks can find:
  - a `check_task_prompt` node naming an unknown function (check 11);
  - a setup graph whose `missing` edge is removed (check 14, at `nodes.check_task_prompt.outcomes`);
  - `missing` resuming at another node, after planting a second function node it can resume at, beside `check_task_prompt` and `setup_done` (check 14);
  - a setup table with a row owning `P0`, passed through `setup_tables=` (check 15);
  - a setup row whose flow has no core (check 15).

  Add one case showing check 7 still finds the planning graph with `counters` removed. The existing `test_a_graph_with_no_iteration_counter_is_found` may already be that case; keep it passing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, with the real setup graph yielding no finding and every planted case its exact violations.
- `git grep -n 'from devscene_flow_host.host.planning_functions import' -- devscene-flow-host/tests/core_agreement.py` still imports `FUNCTIONS`: the planning table is reached through `_FUNCTION_TABLES`, not dropped.

**Deviations from plan:**
- The check-6/7 gating also covers the no-core path: a flow missing from `CORE_FOR_FLOW` gets the `findings-folder-in-core` / `cap-matches-core` "has no core" findings only when it has something to compare, since those findings are those checks' own. The planning graph has both, so `test_a_flow_with_no_core_is_found` keeps those two lines.
- `test_a_flow_with_no_core_is_found` now also expects one `function-bound` finding for each of the planning graph's ten function nodes. The plan's own rule causes this: a flow with no function table makes every function node a finding.
- The setup clause "the engine is a key of `tables`" is reported at `setup.<engine>`, not `setup.<engine>[<i>]`, matching how the `tables.<engine>` refusal is reported for the phase tables. It is covered by the new `test_a_setup_engine_with_no_phase_table_is_found`. `test_a_setup_graph_routing_a_ledger_is_found` and `test_a_missing_task_prompt_routed_to_a_node_is_found` were added so every new clause has its own case.
- Existing check-15 cases that pass their own `graphs` or `tables` now include the setup graph (`test_a_row_whose_flow_has_no_core_is_found`, `test_an_id_in_two_rows_is_found`) or pass `setup_tables={}` (`test_an_engine_with_no_template_block_refuses_to_pass`). This keeps each one to a single change. `test_a_row_with_no_graph_is_found` now also expects the `setup.task[0]` no-graph finding.
- Check 7 on the planning graph without `counters.iteration` stays covered by the existing `test_a_graph_with_no_iteration_counter_is_found`. Removing `counters` entirely would leave `plan_round` naming a counter the graph no longer declares, so that mutant was not built; this rests on reading the graph, not on a load attempt. The existing case still passes.
