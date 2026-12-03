### Task 7 — Walk a setup row: `run_setup`, its entry rule and its parks

**Goal:** Add `host/setup_run.py`, which walks one setup row's graph to its `RunExit` and acts on that exit. It decides where the walk enters (the ticked-but-parked rule, applied to the row's own function-node parks), runs the walk through GraphScene's `start_run` / `continue_run`, writes a park only after checking that none already stands, and reports the answered setup pairs it consumed. Keep every setup pair away from the planning writer.

**Depends on:**
- **Task 3.** `records/clarifications.py` → `read_open_questions(repo_root, state_dir, branch) -> tuple[OpenQuestion, ...]`, where `OpenQuestion(index, question, raised_by)` is an unanswered top-level question with its origin.
- **Task 4.** `host/walking.py` → `open_walker(repo_root, branch, graph)` opens the store of `graph.flow`, `<stateDir>/.flow_walker_state/task_setup/<enc>.json`, so the setup walk never overwrites the planning walk.
- **Task 5.** `host/setup_functions.py` → `SetupFunctions(*, repo_root, state_dir, branch)`, `CHECK_TASK_PROMPT`, `PRESENT_OUTCOME`, `MISSING_OUTCOME`. `check_task_prompt` returns `Completed("present")` or `Completed("missing", <repo-relative prompt path>)`. Task 5 also adds `host/phases.py` → `Phase`, `TASK_SETUP_PHASE = Phase("task_setup", (), "[setup-drive] ")` and `SETUP_FLOWS`.
- **Task 1's graph.** `check_task_prompt` routes `present` to the terminal node `setup_done`, whose `end` binding `<setup_done>` makes the walk's exit an `End`, and `missing` and `error` to `<ask>` (an interrupt, `resumeOutcome` `answered`), resuming at itself.

**Where this task stops.** `run_setup` is called by **Task 8's** `run_engine`, which runs it after the kill switch, STOP and branch checks and before `require_ledger`, and turns its outcome into the drive's. This task does not touch `engine_run.py` or the command.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py` — `setup_origin`
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` — the writer-pair filter
- `devscene-flow-host/tests/test_setup_run.py` (new)
- `devscene-flow-host/tests/test_planning_entry.py` — one case
- `devscene-flow-host/tests/test_call_failures.py` — the `setup_origin` cases

**Work:**

- [ ] `setup_run.py`, the interface and the entry rule:
  - **`SetupRequest`.** A frozen dataclass with fields `branch, worktree, main_repo, state_dir, graph: FlowGraph, log_path, formatter, observations, narrate: Callable[[str], None]`.
  - **`SetupOutcome`.** `kind: Literal["passed", "park", "pause", "stop"]`, `consumed: tuple[int, ...] = ()` and `session_rows: tuple[str, ...] = ()`.
  - **`async def run_setup(request) -> SetupOutcome`.** Open `open_walker(worktree, branch, graph)` and read the saved step. A saved walk the store cannot read (its `ValueError`) counts as no saved walk. Then, in this order:
    - A saved `Interrupt` at a `FunctionNode` of the graph, resuming at that same node, with an **answered** pair for which `call_failures.setup_origin(pair) == (graph.flow, interrupt.node)`: `continue_run` with the interrupt's `resume_outcome`, which re-runs the check. The match goes through `setup_origin` and nothing else, so it parses the read-back `raised_by` exactly as the writer-pair filter does.
    - The same `Interrupt` **unanswered**: return `park` after narrating `host/run_exits.py` → `STILL_PARKED_LINE`. Run nothing and write nothing (`harness-runs/lessons.md` → "A park is left only by its answer").
    - A saved `Call`: `continue_run` with `outcome=None`.
    - Anything else, including no walk and a saved `End` from the last launch: `start_run` from the graph's start. A setup row runs on every launch.
  - **`setup_origin(pair: AnsweredPair) -> tuple[str, str] | None`.** Place it in `host/call_failures.py`, beside `function_origin`, not in `setup_run.py`. `planning_entry.py` already imports `call_failures`, while `setup_run` → `run_exits` → `planning_entry` would make an import cycle. It parses `raised_by` in the form it is read back. `host/run_records.py` → `write_park` writes `Raised by: <raised_by>` followed by `RAISED_BY_SUFFIX` (`" (script-driven planning)"`), and `records/clarifications.py` → `_raised_by` returns everything after `Raised by: `, so a setup park reads back as `"task_setup check_task_prompt (script-driven planning)"`. The rule: take `pair.raised_by` (`None` gives `None`); if it ends with `run_records.RAISED_BY_SUFFIX` (imported from its owner, never retyped), strip that suffix; the remainder must be exactly two space-separated words, `flow` and `node`, with `flow` in `host/phases.py` → `SETUP_FLOWS`. Then it returns `(flow, node)`, else `None`. Add it to that module's docstring rule, next to the existing "before the first space" rule of `function_origin`, which is unchanged.
- [ ] `setup_run.py`, the run. Compose `start_run` / `continue_run` with:
  - `signals=FileRunSignals(worktree, state_dir)`;
  - `counter=FileDispatchCounter(worktree, state_dir)`, not reset, since calls spend no dispatch;
  - `limits=planning_limits()` and `failure_outcome=call_failures.FAILURE_OUTCOME`;
  - `functions=SetupFunctions(...)`;
  - a `NodeSessions` (built as `host/planning_run.py` builds one) as `sink` and `call_sink`, closed in a `finally`;
  - an executor whose `run` raises `LookupError("the setup graph dispatches no agent")`.

  `consumed` is the indices of every answered pair whose `setup_origin` names this graph's flow, ascending, whenever a walk ran. `session_rows` is the sessions' rows, as `planning_run` takes them.
- [ ] `setup_run.py`, acting on the exit:
  - **`End`** is `passed`, narrating `SETUP_PASSED_NARRATION = "setup: passed"`.
  - **`Interrupt` at function node `N`.** Check before writing. If `read_open_questions` holds a question whose `raised_by` is `"<flow> <N> (script-driven planning)"`, narrate `ALREADY_PARKED_NARRATION = "setup: the park raised by {node} is still unanswered; not written again"` and write nothing. Otherwise write one park through `host/run_records.py` → `write_park(raised_by=f"{flow} {N}", …)`:
    - when `NodeSessions.launch_result(N)` is `Completed(MISSING_OUTCOME, path)`, the park is `MISSING_PROMPT_TITLE = "The task prompt is missing"` with `MISSING_PROMPT_BODY`;
    - otherwise it is `host/call_failures.py` → `function_failure_park(node, result)`'s title and body.

    Narrate `run_exits.PARKED_LINE`. Return `park`.
  - **`Halt("stop")`** is handed to `run_exits.act_on_exit(PlanningOutcome("stop_file"), …)` over this graph, as `engine_run._act_before_rows` does, returning its kind.
  - **`Halt("pause")`** writes `run_records.write_pause(phase="setup", next_step=f"call {N}")`, narrates `run_exits.PAUSED_LINE` with phase `setup`, and returns `pause`.
  - **Every other exit** (`Stop`, `Refused`, any other `Halt`) raises `ValueError` naming the exit and the node. The setup graph binds none of them, so one is a host or graph defect (exit `2`).

  **`MISSING_PROMPT_BODY`** names the path `{path}` and states the two routes. On a local run, the watcher copies the prompt from its inbox into the run copy before each launch: take the inbox's path and wording from `docs/watcher.md`. On a GitHub job, the prompt comes from the branch, so it is committed there. The body ends in one `## Q1 — Has the task prompt been supplied?` section saying that answering re-runs the check, and a prompt still missing parks again. The format is `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format`, which `write_park` already writes.

  The module docstring states this whole rule under *"The rule:"*. Under *"Deliberately not covered"* it lists the screen, the run mode, the ledger, pins, and that the watcher launches no drive while a top-level question is unanswered.
- [ ] `planning_entry.py`: the writer pairs also drop a pair whose `call_failures.setup_origin` is not `None` (add it beside the `GRAPH_CHANGE_RAISER` filter, and to the docstring's writer-pairs sentence). This keeps a setup park's answer from reaching `plan_writer` in the drive where `run_setup` consumed it, before the watcher archives it.

  `test_call_failures.py`: `setup_origin` cases on hand-built `AnsweredPair`s, every expected value a literal:
  - `raised_by="task_setup check_task_prompt (script-driven planning)"`, the exact value `write_park` writes and `_raised_by` reads back, gives `("task_setup", "check_task_prompt")`;
  - `"task_setup check_task_prompt"`, without the suffix, gives the same;
  - `"commit_round_pass (script-driven planning)"`, a planning function-node origin, gives `None`, and so do `"task_plan_writing plan_writer (script-driven planning)"` (flow not in `SETUP_FLOWS`) and `None`.
  Extend the module docstring's rule with the `setup_origin` sentence.

  `test_planning_entry.py`: one case where an answered pair raised by `task_setup check_task_prompt (script-driven planning)` (the read-back form) is not a writer pair. With `P1` open and no other pair, the start is `plan_writer` with no pairs.
- [ ] `test_setup_run.py`: under `tmp_path`, plant the configuration, the clarifications directory and the task prompt, and load the real `cli/templates/scripts/flows/task_setup.graph.json` read-only. One case per clause, with literal expected values:
  - the prompt present gives `passed`, the narration, and no question file;
  - the prompt missing gives `park`, one `question_1.md` whose first line is `# The task prompt is missing` and whose `Raised by:` line is `Raised by: task_setup check_task_prompt (script-driven planning)`;
  - a second `run_setup` with that park unanswered gives `park` with no `question_2.md`, the check-before-write. The saved interrupt path narrates `STILL_PARKED_LINE`;
  - the park answered and the prompt planted gives `passed` with `consumed == (1,)`;
  - the park answered and the prompt still missing writes `question_2.md`, again with `consumed == (1,)`;
  - a pre-existing unanswered `question_1.md` raised by `task_setup check_task_prompt` with no saved walk writes no second park;
  - a STOP file planted gives `stop`;
  - a `PAUSE` request gives `pause`, with `PAUSE_ACK` written.

  The header opens with *"The rule this file exists to enforce"*.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_run.py`, `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_call_failures.py` pass. `test_setup_run.py`'s "park answered and prompt planted" case gives `consumed == (1,)`, which holds only when `setup_origin` reads the suffixed `raised_by`.
- No setup case's walk file sits outside `<stateDir>/.flow_walker_state/task_setup/`, and the planning walk path is never written by `run_setup`.
