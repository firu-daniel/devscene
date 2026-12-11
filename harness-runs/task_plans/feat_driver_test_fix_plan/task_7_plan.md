### Task 7 — Run the gates row's dispatches, parks and answer pairs in `run_gates_row`

**Goal:** Turn `host/run_gates_run.py` from a function-only row into one that runs headless sessions. It composes `ClaudeExecutor` with Task 4's builder and executor, leaves an unanswered park standing, writes every G.2/G.3 park itself through Task 5's texts, and delivers G.0's answer pairs to the writer. Each pair is consumed only once G.3's commit lands.

**Depends on:**
- Task 2 — the graph's dispatch nodes `write`, `revise` and `arch`. Its `<escalate>` stops have reasons `not_fixable` (at function node `unfixable_push`), `questions`, `blocker`, `error` (at `write`, `revise` or `arch`) and `cap` (at `arch`); `branch_gone` is unchanged.
- Task 3 — `resolve_gate_round(...)` → `GateRound(number, arm, pairs)`, with `pairs` non-empty only on arm `answer`, and `test_fix_plan_path`.
- Task 4 — `GatesPromptBuilder(graph, *, plugin_dir, repo_root, state_dir, branch, memory, answer_pairs)`, `GatesExecutor(inner, *, repo_root, state_dir, branch, memory, documents, narrate)` and `GatesMemory` (`questions()`, `blocker()`, `findings()`).
- Task 5 — `gates_park(reason, *, node, gate_round, index_path, under_clause, questions, blocker, findings_file, cap) -> GatesPark(title, body)`.
- Task 6 — `RunGatesFunctions(..., on_plan_committed=…)`.

**Where this layer stops.** This task does not touch `host/engine_run.py`. Passing the agent CLI fields into `RunGatesRequest` and reporting the row's held pairs on a park are **Task 8**'s. Until Task 8 lands, the new request fields default so the existing caller still builds.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/tests/test_run_gates_run.py`

**The contract this task produces** (consumed by Task 8): `RunGatesRequest` gains `plugin_dir: Path`, `plugin_dir_added: bool`, `command: tuple[str, ...]`, `shared_args: tuple[str, ...]`, `venv: Path | None` and `scratch: Path`, with the same meaning as `host/loop_run.py` → `LoopRequest`'s fields of those names. `RunGatesOutcome` keeps `kind`, `consumed` and `next_entry`. `GATES_ANSWER_LABEL: Final = "the test fix plan"` is the `ReviewAnswers` label.

**Work:**

- [ ] The entry. Before anything runs, any open question (`read_open_questions`) whose `raised_by` is `task_run_gates <node>` + `RAISED_BY_SUFFIX`, for any node of the graph, makes the drive `park`: narrate `STILL_PARKED_LINE` with those nodes, run nothing and write nothing (`harness-runs/lessons.md` → *"A park is left only by its answer"*). This covers the `<escalate>` parks, whose saved walk is a `Stop`, as well as today's function interrupts. Otherwise keep today's rules: an answered self-resuming function `Interrupt` continues, a saved `Call` continues, and anything else starts from `resolve`.
- [ ] The executor. Build one `GatesMemory`. Build one `ReviewAnswers` over `resolve_gate_round(…).pairs` at drive start, labelled `GATES_ANSWER_LABEL`, so it is empty off the `answer` arm. Give the `GatesPromptBuilder` its `deliver` as `answer_pairs`. Compose `ClaudeExecutor` exactly as `host/loop_run.py` → `run_entry_loop` does: `graph_contracts`, `read_plugin_name`, `session_args`, `agent_args` over `read_mcp_servers` and `scratch`, `session_env(environ, venv=…)`, `NODE_INACTIVITY_LIMIT_SECONDS`, and the `NodeSessions` as usage and stream sink. Wrap it in `GatesExecutor` with `documents=sessions.return_document`. Pass `on_plan_committed=lambda: answers.review_committed(GATES_ANSWER_LABEL)` to `RunGatesFunctions`. Delete `_NoDispatch` and `NO_DISPATCH`. Signals, the time budget, `EverySet(…, exempt=RUN_GATES_EXEMPT)` and the dispatch counter stay as they are.
- [ ] Acting on a `Stop` bound `<escalate>` whose reason is one of `not_fixable`, `questions`, `blocker`, `error` or `cap`:
  - Re-resolve the round from the tree. Under the clause means its arm is `answer`.
  - Render `gates_park(reason, node=exit_.node, gate_round=j, index_path=test_fix_plan_path(…, j), under_clause=…, questions=memory.questions(), blocker=memory.blocker(), findings_file=memory.findings(), cap=graph.counters["iteration"].cap)`.
  - Write it through `run_records.write_park`, raised by `task_run_gates <node>`. Keep today's `ALREADY_PARKED_NARRATION` check, then narrate `PARKED_LINE` and return `park`.
  - A `branch_gone` `Stop` still goes through `act_on_exit`. Every other exit is acted on as today.
- [ ] `consumed`, computed whatever the exit. First, every answered pair whose `call_failures.origin_node` is any node of this graph — not only a function node, as today — and that is not among the drive-start `GateRound.pairs`, whenever a walk ran. Such a pair's answer is read by no agent (`plan_orchestration_instructions_core.md` → **Which Phase G answers G.0 consumes.**). Then `answers.consumed()`, the delivered pairs whose G.3 commit landed in this drive (`harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"*). Ascending, without duplicates. Update the module docstring: the rule for each of the four bullets above, and that the graph now has dispatch nodes.
- [ ] `tests/test_run_gates_run.py`, extending the existing cases with the suite's `fake_claude.py` scenario and fake launcher, records under `tmp_path`:
  - an unanswered `task_run_gates write` question parks with nothing run;
  - a writer `questions` stop with no index writes one park whose body has no `Test fix plan:` line, and on an `answer` tree has it;
  - an `unfixable_push` stop writes the not-fixable park;
  - an answered `task_run_gates write` pair on a `run` tree is in `consumed`;
  - on an `answer` tree the pending pairs are absent from `consumed` when the drive parks before G.3, and present when G.3 lands.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` passes.
- `git grep -n "_NoDispatch\|NO_DISPATCH" -- devscene-flow-host` prints nothing.
- No park text is assembled in this module: every title and body comes from `gates_park` or `function_failure_park`.
