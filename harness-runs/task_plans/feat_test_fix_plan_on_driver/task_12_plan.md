### Task 12 — `run_gates_row` dispatches G.2's sessions, writes G.2's parks, keeps an unanswered one standing, and consumes answer-mode pairs

**Goal:** One drive of the grown `task_run_gates` row. It composes a real executor in place of `_NoDispatch`, acts on G.2's `<escalate>` stops by writing the row's own parks, runs nothing while such a park is unanswered, and reports the answer-mode pairs a landed commit consumed.

**Depends on:**
- **Task 1**'s graph: dispatch nodes `write`, `answer`, `revise` and `gate`; `<escalate>` stops with reasons `questions`, `blocker`, `error` and `cap` at those nodes, `unfixable` at `route`, and `branch_gone` at the push nodes.
- **Task 6**: `host/fix_plan_prompts.py` → `FixPlanPromptBuilder(*, repo_root, state_dir, branch, memory)`, `FixPlanMemory`, `GATE_NODE`.
- **Task 7**: `host/fix_plan_executor.py` → `FixPlanExecutor(inner, *, repo_root, state_dir, branch, memory, documents, narrate)`.
- **Task 8**: `host/run_gates.py` → `RunGatesFunctions(…).consumed_answers`, a tuple of pair indices.
- **Task 9**: `host/gate_parks.py` → `gate_park(stop, *, gate_round, index, document, reason_text) -> GatePark(raised_by, title, body)` and `is_gate_park_raiser(raised_by) -> bool`.

**Where this layer stops.** The row runner only. Task 13 passes the new request fields from the engine. Task 14 walks every route end to end. Routing, prompts, return reading and park text stay in the modules above. A park is left only by its answer (`harness-runs/lessons.md` → *"A park is left only by its answer"*), and an answered park is archived only once the unit it rules on has landed (*"An answered park is archived only once…"*).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/tests/test_run_gates_run.py`

**Work:**

- [ ] **The request and the executor.**
  - `RunGatesRequest` gains the executor fields `host/loop_run.py` → `LoopRequest` carries: `plugin_dir`, `plugin_dir_added`, `command`, `shared_args`, `venv` and `scratch`.
  - Replace `_NoDispatch` with `ClaudeExecutor`, composed as `run_entry_loop` composes it: its contracts from `plugin_dir`, `session_args`, `agent_args` over `read_mcp_servers` and `scratch`, `session_env(request.environ, venv=request.venv)`, and the `NodeSessions` as usage and stream sink.
  - Its `agent_prompt_builder` is a `FixPlanPromptBuilder`, sharing one `FixPlanMemory` with a `FixPlanExecutor` that wraps it. `documents` is `sessions.return_document` and `narrate` is `request.narrate`.
  - Keep `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)`, so each dispatch is budgeted and the gate round stays exempt.
- [ ] **The entry rule.**
  - Before the existing saved-walk checks, read `read_open_questions`. An open question whose `raised_by`, less `RAISED_BY_SUFFIX`, satisfies `is_gate_park_raiser` narrates `STILL_PARKED_LINE` with `nodes` set to `G.2`, since the raiser names a phase rather than a node, and returns `RunGatesOutcome("park")`. It runs nothing and writes nothing.
  - Every other entry is unchanged: a saved Stop, Dispatch or End still starts at `resolve`, where G.0 re-derives the round.
- [ ] **Acting on G.2's stops.** A `Stop` bound `<escalate>` whose reason is `questions`, `blocker`, `error` or `cap` at a dispatch node, or `unfixable` at `route`, is written through `run_records.write_park`. The park is `gate_park(…)` given:
  - `gate_round` and `index`, by where the stop was raised:
    - **at a dispatch node** (`questions`, `blocker`, `error`, `cap`): `gate_round` is `resolve_gate_round(…, TASK_GATE_KEY)`, and `index` is `test_fix_plan_path(…, gate_round.number)`. Before G.3's commit, round `j`'s index is untracked or pending, so G.0 still resolves round `j`.
    - **`unfixable` at `route`:** the highest-numbered entry of `records/test_fix_plans.py` → `list_fix_plan_indices(repo_root, state_dir, branch, TASK_GATE_KEY)`, the index `route_fix_plan` just read. `index` is that entry's `rel`, and `gate_round` is `GateRound(<that entry's number>, "run")`, so the park names no clause line Task 9 would add under `answer`. Never `resolve_gate_round` here: by `route`, G.3 has committed the index, which has no entry, no `Park answer consumed:` line and no pair naming it yet. So `resolve_gate_round` counts it complete and returns round `j + 1`, a path that does not exist, and the answer would never reach the writer (`harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"*). The list cannot be empty here, since `route_fix_plan` just read an index. If it is, the stop goes to `act_on_exit` as an `error` and writes no G.2 park.
  - `document`: `sessions.return_document(stop.node)`;
  - `reason_text`: for `cap`, the memory's findings file; otherwise the node's launch result reason, as `run_exits` reads `_launch_reason`.

  Then narrate `PARKED_LINE`, add `act_on_exit`'s escalation observation (`FLOW_EFFICIENCY`, `ESCALATE_PROBLEM`, `PARKED_COST`), and return `park`. Every other `Stop`, `branch_gone` among them, goes to `act_on_exit` as today.
- [ ] **`consumed`, the pause and the docstring.**
  - `consumed` becomes the function-origin pairs as today, plus `functions.consumed_answers`, ascending, without duplicates. A pair a G.2 park raised has no function origin, because its raiser is an origin, not `task_run_gates <node>`, so it is consumed only by the answer-mode commit landing. An unconsumed pair stays where G.0's lookup reads it: top level, or `answered/` after the watcher's archive.
  - `RunGatesOutcome` gains `session_rows`, the drive's `NodeSessions.rows`, or `()` when no walk ran, so the engine records G.2's sessions as it records a loop row's.
  - A `Halt` with a pending `Dispatch` writes the pause with next step `dispatch <node>` (`DISPATCH_NEXT_STEP`), and a pending `Call` keeps `call <node>`.
  - Rewrite the module docstring for all of this.
- [ ] **`tests/test_run_gates_run.py`.**
  - Update the existing cases for the new request fields and the `fail` → `write` route.
  - Each agent session is `fake_planning_agent.py`, scripted per case.
  - Add one case per new rule:
    - a writer `questions` stop writes one park titled `Phase G test-fix-plan-writer` with its `Raised by:` line `Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)`;
    - round 1's `write` returns `fixable: 0`; after the commit, push and `route`, the park's `Raised by:` line is `Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)` and its `Test fix plan:` line names `state/test_fix_plans/b_task_round_1.md`, never round 2's;
    - a second drive with that park unanswered narrates `STILL_PARKED_LINE`, launches nothing and dispatches nothing;
    - an answer-mode drive whose commit lands reports the delivered pair's index in `consumed`;
    - the same drive halted by PAUSE before the commit does not report it;
    - a PAUSE pending at `gate` writes `dispatch gate`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` passes. Every expected line, path and index is a literal written from this file's rules.
