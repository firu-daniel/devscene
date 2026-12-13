### Task 11 — Add `run_statistics_row`: one drive of the statistics row, and its exits

**Goal:** Run the statistics graph once per drive, resume it without dispatching the writer again after its commit, and turn each exit into the outcome the engine acts on.

**Depends on:**

- Task 1, the graph `task_branch_statistics`: `write` (dispatch), `commit` and `tick` (functions), each function node's `error` bound `<ask>` resuming at itself, `commit` flagged `atomicWithPredecessor` so that PAUSE and the time budget never stop the drive between `write` and `commit` while STOP still does, and the terminal `<statistics_end>`.
- Task 4, after which the core's D.1 heading holds exactly one fenced block. `CorePromptBuilder` cuts it and fills `<branch>` and `<state_dir>`.
- Task 9, `host/row_walk.py`: `KillSwitchSignals(inner, main_repo)`, `open_park_nodes(graph, repo_root, state_dir, branch)`, `park_once(*, graph, node, title, body, repo_root, state_dir, branch, narrate, already_parked)`, `pending_node(walker)` and `NO_NODE`.
- Task 10, `host/statistics_step.py`: `StatisticsExecutor(inner, *, graph, documents, narrate, observations)` and `StatisticsFunctions`.

**Where this task stops.** It does not decide whether the row runs, or where the drive hands off; that is the engine's, in Task 13.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py` (new)
- `devscene-flow-host/tests/test_statistics_run.py` (new)

**Work:**

- [ ] **The shapes.** `StatisticsRequest`, frozen, with `branch`, `worktree`, `main_repo`, `state_dir`, `graph`, `log_path`, `formatter`, `observations`, `narrate`, `environ`, `plugin_dir`, `plugin_dir_added`, `command`, `shared_args`, `venv` and `scratch`. `StatisticsOutcome(kind: StopKind, consumed=(), session_rows=())`. `async run_statistics_row(request) -> StatisticsOutcome`.
- [ ] **The entry**, in this order, an unreadable saved walk counting as none:
  - an open question raised by a node of this graph is `park`: narrate `STILL_PARKED_LINE`, run nothing, write nothing;
  - a saved `Interrupt` at a function node resuming at itself continues with its `resume_outcome` when `answered_function_interrupt` holds, and is `park` as above when it does not;
  - a saved `Call` continues with `outcome=None`, so a drive stopped at `commit` or `tick` never dispatches the writer again;
  - anything else starts at `write`.
- [ ] **The run**, composed as `run_gates_row` composes its own: `EverySet(MAX_CONCURRENT_DISPATCHES)` under a `TimeBudget`, wrapped in `KillSwitchSignals`; the dispatch counter created only when absent; `planning_limits()`; `FAILURE_OUTCOME`; one `NodeSessions`, closed in a `finally`; and a `ClaudeExecutor` with `CorePromptBuilder`, inside `StatisticsExecutor`. Build the executor at the first dispatch, so a resumed commit reads no plugin file.
- [ ] **The exits.**
  - `End` is `handed_off`.
  - An `<ask>` interrupt at a function node is `park`, its text `function_failure_park`'s, written through `park_once`.
  - `Halt("stop")` goes through `act_on_exit`, telling the kill switch from STOP as `run_gates_row` does.
  - `Halt("pause")` and `Halt("undelivered")` write the pause record under phase `D`, a budget stop with its detail, and are `pause`, `budget` or `undelivered`.
  - Any other exit is a `ValueError` naming it.

  `consumed` is every answered pair raised by `<flow> <node>` of this graph, matched on the flow name too because `commit` is a node id other graphs use. `session_rows` is the sessions' rows.
- [ ] **`test_statistics_run.py`**, over the shipped graph, the real `plugin/`, `fake_planning_agent.py` and stub scripts. Cases: written and committed; `not_written`; a return that fails its schema on every attempt; a refused tick that parks once, stays parked unanswered, and once answered re-runs the tick with no writer session; a saved call at `commit`, left by STOP or by a killed drive, that commits with no new writer session; STOP; a PAUSE raised while the writer runs, where the commit still lands and the drive ends `handed_off`; a PAUSE standing before `write`, which dispatches nothing and writes the pause record; an undelivered writer.

**Verification:**

- `tests/test_statistics_run.py` passes. The writer's prompt is asserted as a literal: `Write branch statistics. Branch: feat_x. Story index: <state>/story_plans/feat_x_story_plan.md. Output: <state>/branch_statistics/feat_x/statistics.md.`, with the fixture's own state directory in place of `<state>`.
- The `not_written` and failing-return cases write no question file.

**Deviations from plan:**

- `FirstDispatchExecutor`, the executor built at the first dispatch, was private to `host/run_gates_run.py`. It moved to `host/row_walk.py` so that both rows use one copy, which edits those two files beyond the plan's targets. `tests/test_statistics_run.py` exercises it; the Run gates phase runs the gates row's own suites.
- **Assumption:** an answered park is matched on the flow name for the resume too, not only for `consumed`: `answered_function_interrupt` is given this graph's own pairs, because alone it also accepts a bare `commit` or `tick` origin. Reversible: it is one filter in `run_statistics_row`.
- `tests/test_statistics_run.py` adds three cases the plan does not list: the kill switch, a budget stop before `tick`, and pairs raised by other flows.
