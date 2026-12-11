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
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` (lift `_launch_reason` only)
- `devscene-flow-host/tests/test_run_gates_run.py`

**Work:**

- [ ] **The request and the executor.**
  - `RunGatesRequest` gains the executor fields `host/loop_run.py` → `LoopRequest` carries, declared after `read_process_table`, **each with a default**, so every existing keyword construction in a file another task owns (`host/engine_run.py` → `_run_gates_row`, Task 13's; `tests/test_run_gates_drive.py`, Task 14's) still type-checks under the unit's whole-tree `commands.typecheck` (`mypy` strict over `src` and `tests`): `plugin_dir: Path | None = None`, `plugin_dir_added: bool = False`, `command: tuple[str, ...] = ()`, `shared_args: tuple[str, ...] = ()`, `venv: Path | None = None`, `scratch: Path | None = None`. This task edits neither of those two files.
  - `run_gates_row` raises `ValueError` naming the field (`RunGatesRequest.plugin_dir is unset; the row cannot compose its executor`, and the same for `scratch`) when it composes `ClaudeExecutor` with `plugin_dir` or `scratch` still `None`.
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
  - `reason_text`: for `cap`, the memory's findings file; otherwise the node's launch result reason, through `host/run_exits.py` → `launch_reason(sessions, node)`.
    - **The read has one owner.** In `host/run_exits.py`, move the body of the handler's private `_launch_reason` into a module-level `launch_reason(sessions: NodeSessions | None, node: str) -> str | None`: a `Failed`'s `reason`, a `Completed`'s `detail`, each `or None`, else `None`. The method keeps its name and delegates (`return launch_reason(self._outcome.sessions, node)`); `run_gates_run.py` imports the function. No second body of the read (`.claude/context/conventions.md` → `### Where a new responsibility goes`). Nothing else in `run_exits.py` changes, so its suite is untouched.

  Then narrate `PARKED_LINE`, add `act_on_exit`'s escalation observation (`FLOW_EFFICIENCY`, `ESCALATE_PROBLEM`, `PARKED_COST`), and return `park`. Every other `Stop`, `branch_gone` among them, goes to `act_on_exit` as today.
- [ ] **`consumed`, the pause and the docstring.**
  - `consumed` becomes the function-origin pairs as today, plus `functions.consumed_answers`, ascending, without duplicates. A pair a G.2 park raised has no function origin, because its raiser is an origin, not `task_run_gates <node>`, so it is consumed only by the answer-mode commit landing. An unconsumed pair stays where G.0's lookup reads it: top level, or `answered/` after the watcher's archive.
  - `RunGatesOutcome` gains `session_rows`, declared last with the default `()`, the drive's `NodeSessions.rows`, or `()` when no walk ran, so the engine records G.2's sessions as it records a loop row's. The default keeps every existing keyword construction type-checking.
  - A `Halt` with a pending `Dispatch` writes the pause with next step `dispatch <node>`, and a pending `Call` keeps this module's `call <node>`. The dispatch forms already have an owner: import `host/run_exits.py` → `PAUSE_NEXT_STEP` (`"dispatch {nodes}"`) and `BUDGET_NEXT_STEP` (`"dispatch {nodes}; {detail}"`) under the aliases `DISPATCH_NEXT_STEP` and `DISPATCH_BUDGET_NEXT_STEP`, formatted with `nodes=<node>`. Define no new literal for them.
  - Rewrite the module docstring for all of this.
- [ ] **`tests/test_run_gates_run.py`.**
  - Update the existing cases for the new request fields and the `fail` → `write` route.
  - Each agent session is `fake_planning_agent.py`, scripted per case. Every scripted writer `returned` also scripts the suite's existing `writes` key with the index its return names (and any `finding_<N>.md`), because Task 7's executor turns a `returned` whose index is not a file into `Failed("agent", …)` (`harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer … write the field too"*). `fake_planning_agent.py` itself is not edited.
  - Add one case per new rule:
    - a request with `plugin_dir=None` (and, separately, `scratch=None`) that reaches the writer raises `ValueError` naming that field;
    - a writer `questions` stop writes one park titled `Phase G test-fix-plan-writer` with its `Raised by:` line `Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)`;
    - round 1's `write` returns `fixable: 0` and its `writes` puts `state/test_fix_plans/b_task_round_1.md` on disk with a `## Not fixable on this branch` section and no open entry; after the commit, push and `route`, the park's `Raised by:` line is `Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)` and its `Test fix plan:` line names `state/test_fix_plans/b_task_round_1.md`, never round 2's;
    - a second drive with that park unanswered narrates `STILL_PARKED_LINE`, launches nothing and dispatches nothing;
    - an answer-mode drive whose commit lands reports the delivered pair's index in `consumed`;
    - the same drive halted by PAUSE before the commit does not report it;
    - a PAUSE pending at `gate` writes `dispatch gate`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` passes. Every expected line, path and index is a literal written from this file's rules.

**Deviations from plan:**
- **Assumption:** the `ClaudeExecutor` is composed at the drive's first dispatch (`_FirstDispatchClaude` in `host/run_gates_run.py`), not when the drive starts. So the `ValueError` for an unset `plugin_dir` / `scratch` is raised only once the walk reaches the writer, which the plan's test wording ("that reaches the writer") asks for, and a drive that dispatches nothing still needs none of those fields: `host/engine_run.py` → `_run_gates_row` passes none of them until Task 13. This is reversible: moving the `_compose` call to the drive's start is a one-line change.
- The new cases use this suite's existing fixture, state dir `harness-runs` and branch `feat_x`, so the plan's literal `state/test_fix_plans/b_task_round_1.md` is asserted as `harness-runs/test_fix_plans/feat_x_task_round_1.md`, and the round-2 path that must be absent as `harness-runs/test_fix_plans/feat_x_task_round_2.md`.
- The suite's commit-wrapper stub now runs `git add -A` and `git commit --allow-empty` before it prints its record, because `route_fix_plan` requires the index to be tracked and unmodified. Without the commit, every G.3 route would park at `route` with `error`.
- On `unfixable` at `route` with no index listed, the plan says the stop "goes to `act_on_exit` as an `error`". This is implemented as `dataclasses.replace(stop, reason="error")` handed to `act_on_exit`. No test covers it: the graph only reaches that state when the index disappears between `route_fix_plan`'s read and the act.
- The existing parametrized fail / in-session case is split in two. In-session still hands off at `G`. Fail now takes the `write` → `gate` → `commit_plan` → `plan_push` → `route` (`fix`) route and hands off at `G`.
- `tests/test_run_gates_drive.py` (Task 14's, not edited) → `test_no_index_and_a_fail_hands_off_at_g_with_no_commit` still expects fail → hand-off. With `fail` routed to `write` and no `plugin_dir`, it now raises the new `ValueError`. This is deferred to the Run gates phase and to Task 14, which owns that file. That file was not run here.
