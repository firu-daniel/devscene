### 1. A failed function-node call restarts planning at `plan_writer` instead of re-running that call

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` (`_start_entry`) — "return UI_WRITER_ENTRY if ui_pairs else PLAN_WRITER_ENTRY"; with `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` (`_Actor._escalate`) — "stop.agent or PLAN_ROUND_RAISER"; and `cli/templates/scripts/flows/task_plan_writing.graph.json` (every `"kind": "function"` node) — `"error": { "binding": "<escalate>", "reason": "error" }`
**Class:** Wrong behaviour
**Failure:** Take the skeptic's probe: P1 and P2 are `x` and the planning driver's `commit_task_plan` call fails. `act_on_exit` → `_escalate` parks it as `Raised by: plan_round`. Once the user answers, the next drive's `decide_planning_entry` finds a finished walk (a `Stop`), keeps the answer as a writer pair, and `_start_entry` returns `plan_writer` before it reads the ledger. That drive reopens the approved plan and re-runs the review round and the UI loop, instead of re-running only `commit_task_plan`.

#### What the code does today (verified in the current tree)

- **The graph.** Every function node in `cli/templates/scripts/flows/task_plan_writing.graph.json` routes `error` to `<escalate>`, a `stop` binding. The nodes are `commit_round_pass`, `flip_p1`, `commit_round_fail`, `flip_p2`, `flip_p2_no_ui`, `commit_ui_test_plan`, `commit_task_plan` and `flip_p3`. The self-adopted copy `scripts/flows/task_plan_writing.graph.json` is byte-identical. A `Stop` settles the walk with `awaiting` `done`, so nothing can continue it.
- **The park's origin.** `run_exits.py` → `_Actor._escalate` parks with `stop.agent or PLAN_ROUND_RAISER`. `graphscene/src/graphscene/engine/transitions.py` → `take_binding` sets `agent` to `None` for anything but a dispatch node, so a function node's park reads `Raised by: plan_round (script-driven planning)`. `devscene-flow-host/tests/test_run_exits.py` → `test_an_error_at_a_function_node_parks_the_calls_failed_reason` pins exactly that line.
- **The entry.** `planning_entry.py` → `_writer_pairs` drops only `Phase G` and prompt-injection-screen origins, so the answered function-node park becomes a writer pair. `decide_planning_entry` cannot continue a `Stop`. `_start_entry` then returns `PLAN_WRITER_ENTRY` whenever there is any pair, before it reads `marks.p1` / `marks.p2`.
- **GraphScene accepts the new edge but drops what the call carried.** A function node already accepts an interrupt edge resuming at itself:
  - the schema's `bindingEdge` allows `resume` on a function node's edge;
  - `graphscene/src/graphscene/engine/vocabulary.py` → `_binding_edge_violations` requires `resume` for an interrupt;
  - `graphscene/src/graphscene/engine/static_check.py` → `_walked` follows `resume`;
  - the `error` outcome carries no verdict, so check 3 never sees the self-loop;
  - `graphscene/src/graphscene/engine/walker.py` → `Walker._step` answers a pending `Interrupt` with `arrive(..., pending.resume, closed_round=pending.closed_round)`.

  **The gap:** `transitions.py` → `WalkDraft.from_state` starts `passed=[]` on every step. So the `Interrupt` taken at a pending `Call` carries none of that call's `passed`, and the `Call` re-arrived on resume carries `passed=()`. `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` → `PlanningFunctions._commit_plan_round` needs the last `RoundPassage` in `Call.passed`. A resumed `commit_round_pass` or `commit_round_fail` would therefore fail again on every answer with "commit_plan_round at '…' carries no closed round". This is the gap the review asks GraphScene to close, generically.
- **No test pins it.** No test covers an interrupt at a function node: `graphscene/tests/engine/test_walker.py` → `test_a_binding_at_a_call_carries_its_closed_round` covers only a stop.

#### The fix — run the layers in the tag's order: `cli`, `graphscene`, `devscene-flow-host`, `general`

This fix combines the user's options (c) and (a). Every part of it is flow-neutral in GraphScene and flow-generic in the flow host: planning is the first caller, not the owner.

- [ ] **cli: the graph.** In `cli/templates/scripts/flows/task_plan_writing.graph.json`, change each function node's `error` edge to the graph's interrupt binding, resuming at the node itself. For example, `commit_task_plan`:

  ```json
  "error": { "binding": "<ask>", "resume": "commit_task_plan" }
  ```

  Make the same change on all eight function nodes, each resuming at its own id. `<ask>` is the graph's only interrupt binding (`"resumeOutcome": "answered"`). Reuse it, and declare no new binding. Change nothing else in the graph: the `onCap` stops, the dispatch nodes' `<escalate>` edges and `vocabulary.bindings` stay as they are. Step mode is unaffected, because `devscene-flow-walker` records every call's `done` (`host/calls.py` → `pass_calls`) and never takes `error`.

- [x] **graphscene: carry the failed call's passages through the resume.** This is a generic rule that names no flow, node or ledger:
  - An interrupt taken at a pending `Call` carries that call's `passed` as its own `Interrupt.passed`. Seed it in `Walker._step`'s `isinstance(pending, Call)` branch, or pass it through `follow_edge` / `take_binding` the way `closed_round` is already passed.
  - Answering an interrupt whose `resume` is the node it was taken at, where that node is a function node, re-arrives with the interrupt's `passed` in the draft. The re-arrived `Call` then carries the passages the failed call carried, as it already carries `closed_round`.
  - A dispatch node's interrupt keeps today's behaviour. A `done` edge out of a call must not gain the call's passages on the next action.

  The walk-state wire form does not change: `Interrupt` already has `passed` (`graphscene/src/graphscene/adapters/walk_json.py`), so the version is not raised. State the rule in:
  - `graphscene/src/graphscene/engine/walker.py`'s *"The rule:"*;
  - `graphscene/src/graphscene/model/walk_actions.py`'s field meanings, next to *"`Interrupt.closed_round` is …"*;
  - `graphscene/README.md` → `## The function node`: a function node may route an outcome to an interrupt resuming at itself, and the resumed call carries the failed call's `closed_round` and `passed`.

  Add cases to `graphscene/tests/engine/test_walker.py` beside the `_call_graph` cases. Use a planted graph whose function node routes `crashed` to an interrupt binding resuming at itself. Assert, with literal expected values:
  - the exact `Interrupt`, its `passed` carrying the call's `RoundPassage`;
  - that answering with the resume outcome returns the same `Call`, with its `closed_round` and `passed`;
  - that answering with another outcome is `Refused` with its exact text.

  Add one case to `graphscene/tests/engine/test_run_loop.py`: a function that fails in run mode returns that `Interrupt` as the run exit, and `continue_run` with the resume outcome calls the function again.

- [ ] **devscene-flow-host: a flow-generic module for a failed call's park and resume.** Add a new module in the `host` layer, for example `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`. Its docstring states *"The rule:"* and *"Deliberately not covered"*. It names no planning node, ledger entry or path, so every driver can use it. It holds:
  - `FAILURE_OUTCOME`, moved from `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`, which imports it from here.
  - The park for an `Interrupt` at a `FunctionNode`. `raised_by` is the node's id, never `plan_round` and never an agent. The title and body are built by the host from the call's failure: the node, its `function`, and the failed reason from the call's `NodeResult` (`Failed.reason`, else `Completed.detail`, else "not captured"). The body ends with one question: answering re-runs `<node>` once its cause is fixed, and the function checks before it acts. Keep every literal a `Final` constant in this module.
  - **Whether an answered pair's origin is a function node.** The text before the first space of `AnsweredPair.raised_by` is the id of a `FunctionNode` in the given graph. `write_park` renders the line as `Raised by: <raised_by> (script-driven planning)`.
  - **Whether a saved `Interrupt` at a function node is answered.** The interrupt's node is a `FunctionNode`, its `resume` is that node, and an answered pair's origin names that node.

  Add its own suite, `devscene-flow-host/tests/test_call_failures.py`. It has one case per rule, with the exact park text written from the rule, plus a case where a pair from a dispatch node or from `Phase G` is not a function-node origin.

- [ ] **devscene-flow-host: planning's wiring.**
  - **The exit.** In `run_exits.py` → `_Actor._ask`, an `Interrupt` whose node is a `FunctionNode` of `self._graph` parks through the new module. It is raised by the node, with the body from the call's failure, read from `self._outcome.sessions.launch_result(node)`. Its observation is distinct from `ASK_PROBLEM`, for example "A failed function call parked script-driven planning". Leave the writer-question path unchanged. Update the module docstring's `Interrupt` bullet.
  - **The entry: writer pairs.** In `planning_entry.py` → `_writer_pairs`, which now takes the graph, drop a pair whose origin is a function node, alongside `Phase G` and the screen. A function-node park is then never a writer pair, and it never reaches `_start_entry`'s `pairs` branch.
  - **The entry: a saved interrupt.** In `planning_entry.py` → `decide_planning_entry`, before the existing `Interrupt` handling: a saved `Interrupt` at a function node whose own park is answered is `ContinueWalk(action.resume_outcome, ())`, carrying no writer pairs. If its park is not answered, or the saved walk is lost or unusable, it falls through to `_start_entry`, where the ledger decides. With P1 and P2 resolved, that is `commit_ui_test_plan`, the head of the convergence chain. Update the module docstring's rule list.
  - **`planning_functions.py`.** Change the docstring's *"so the node routes to `<escalate>` without a retry"* to the interrupt resuming at the node.
  - **The tests.** In `devscene-flow-host/tests/test_run_exits.py`, replace `test_an_error_at_a_function_node_parks_the_calls_failed_reason`. The new case is an `Interrupt` at `commit_round_fail` whose park reads `Raised by: commit_round_fail (script-driven planning)` and carries the call's failed reason. In `devscene-flow-host/tests/test_planning_entry.py`, add three cases:
    - P1 and P2 `x`, an answered pair raised by `commit_task_plan` and no saved walk: the result is `StartWalk("commit_ui_test_plan", …)`;
    - a saved `Interrupt` at `commit_task_plan` with its pair answered: the result is `ContinueWalk("answered", ())`;
    - a saved `Interrupt` at `commit_round_pass` with no pair from that node: the ledger decides.

    In `devscene-flow-host/tests/test_planning_run.py`, add the skeptic's probe end to end. P1 and P2 are done and `commit_task_plan` fails once. The park is answered. The next drive calls only `commit_task_plan`, then `flip_p3`, and dispatches no agent.

- [ ] **devscene-flow-host: the core-agreement check.** Add check 12, `function-failure-resumes`, to `devscene-flow-host/tests/core_agreement.py` beside check 11 `function-bound`, and include it in `core_agreement_violations` on both of its return paths. The rule: every function node's `FAILURE_OUTCOME` edge (imported from the new module) is a `BindingEdge` whose binding is an `InterruptBinding` and whose `resume` is the node's own id. Report one violation per node, at `nodes.<id>.outcomes.<FAILURE_OUTCOME>`, or at `nodes.<id>.outcomes` when the edge is missing. Each reason opens with `function-failure-resumes: `. Update the module docstring's check list, which now has seven checks.

  In `devscene-flow-host/tests/test_core_agreement.py`, add one planted case per clause, each asserting the exact violation text:
  - the edge missing;
  - a route edge;
  - a stop binding;
  - an interrupt resuming at another node.

  `test_the_real_graph_agrees_with_the_real_documents` keeps asserting `[]` against the shipped graph, which is today the only graph in `scripts/flows/`.

- [ ] **devscene-flow-host: README.** In `devscene-flow-host/README.md` → `## The planning functions`, under **A function's result.**, change *"every function node routes `error` to `<escalate>`"*: a failed call parks through `<ask>` resuming at its own node, raised by that node, and answering re-runs it. Name the new module and check 12.

- [ ] **general: the self-adopted copy and the design record.** Make `scripts/flows/task_plan_writing.graph.json` byte-identical to the edited template. In `docs/flow-graph-walker.md`, in the **Changed 2026-12-01 (`feat_graphscene_function_nodes`)** paragraph under *Format 4*, replace *"routing `error` to `<escalate>`, so a failed commit parks instead of ending the drive"*. The new text: each function node routes `error` to `<ask>` resuming at itself, so a failed commit parks, raised by that node, and answering it re-runs only that commit. When the walk is lost, the ledger decides the entry, and a failed round commit is then reviewed again. That is the accepted cost.

GraphScene gains no flow, node or ledger meaning from any of this. The only GraphScene change is the generic passage-carrying rule above.

- **Deviations from plan:** (devscene-flow-host layer)
  - `devscene-flow-host/tests/test_run_exits.py` → `test_question_nodes_are_every_node_with_an_outcome_bound_to_ask` would fail once the function nodes route `error` to `<ask>`, and the plan did not name it. It is renamed `test_question_nodes_are_every_dispatch_node_with_an_outcome_bound_to_ask` and counts dispatch nodes only. `QUESTION_NODES` is unchanged: a function node's `<ask>` parks through `host/call_failures.py`, not as a writer's questions.
  - `answered_function_interrupt` counts any answered pair raised by the node, as the plan specifies. If the re-run fails again, the new park is followed by an older answered pair from the same node, so the next drive re-runs the call without a new answer. The function checks before it acts, so the re-run is safe, and at worst it parks again. The module's *"Deliberately not covered"* names this.
  - The end-to-end case in `devscene-flow-host/tests/test_planning_run.py` writes the park through `run_exits.act_on_exit` between the two drives, so the answered pair has the real `Raised by:` line. `_plant_wrapper` gains a `fail_once` parameter for it.
