### Task 7 — Teach `run_setup` to dispatch the screen's reviewer and to act on `<screen_park>`

**Goal:** Make the setup row able to run the screen.

- `run_setup` gets a real executor: `ClaudeExecutor` with Task 6's builder and reply sink, the planning row's agent flags and session environment, and GraphScene's infra retry and refusal rules.
- It enters and leaves `<screen_park>` interrupts by the rule below.
- It writes step 0's fail-closed halt when the reviewer dispatch itself fails.
- `run_engine` hands it everything it needs.

The missing-prompt park's local advice gains the settled reason.

**Depends on:**

- **Task 1.** The graph declares two interrupt bindings:
  - `<ask>`: the host writes the park, raised by `task_setup <node>`, resuming at that node.
  - `<screen_park>`: at `screen_park` / `screen_verdict` with outcome `parked`, the script has already written the park. At the dispatch node `screen_review`, outcome `error` (resume `screen_plan`), it is the reviewer's failure.
- **Task 5.** It provides:
  - `SetupFunctions(*, repo_root, state_dir, branch, main_repo: Path | None = None, engine: str = "task", screen_state: ScreenState | None = None)`. Task 5 gave the three new keywords defaults only so that `run_setup`'s existing three-keyword call kept type-checking until this task. This task passes all three explicitly: `main_repo=request.main_repo`, `engine=request.engine` and `screen_state=<the drive's one ScreenState>`;
  - `host/screen_functions.py` → `ScreenState()`.
- **Task 6.** It provides:
  - `host/screen_dispatch.py` → `ScreenPromptBuilder(graph, *, plugin_dir, state, engine, branch)`. Its rule is **per target, never per dispatch**: every call reads `state.target` afresh and returns a prompt naming that file. Every `screen_review` `Dispatch` of a drive equals every other one, so the builder keeps no dispatch-keyed cache. This task passes it the **same** `ScreenState` it passes to `SetupFunctions`, so the target `screen_plan` sets is the one the prompt names;
  - `ScreenReplySink(inner, *, repo_root, state_dir, branch)`.
- **Task 3.** It provides `host/screen_calls.py` → `SCREEN_ORIGIN`.

**Where this layer stops.** The function outcomes are Task 5's. This task decides entry and exit only. The command's argv and statuses (`commands/run_driver.py`) are unchanged: every new kind is already a `StopKind`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`: `_contracts` becomes the public `graph_contracts`, its one caller updated
- `devscene-flow-host/tests/test_setup_run.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`: its planted plugin gains what the setup row now reads
- `devscene-flow-host/tests/test_run_driver_control.py`: its own planted plugin gains the same files

**Work:**

- [ ] **`SetupRequest` and its executor.**
  - `SetupRequest` gains `plugin_dir`, `command`, `shared_args`, `environ`, `venv`, `scratch`, `plugin_dir_added` and `engine`, typed as `EngineRequest`'s. `run_engine` passes `request.<field>` for each.
  - `run_setup` builds one `ScreenState`, the `SetupFunctions` above over it, and a `ClaudeExecutor` composed as `run_planning` composes its own. Its arguments are:
    - `contracts=graph_contracts(graph, plugin_dir)`;
    - `agent_prompt_builder=ScreenPromptBuilder(…)`;
    - `usage_sink=ScreenReplySink(sessions, …)` and `stream_sink=sessions`;
    - the session args, the agent args and the session environment from `host/agent_flags.py`;
    - `NODE_INACTIVITY_LIMIT_SECONDS`.
  - It passes that executor to `start_run` / `continue_run`. `_NoAgentExecutor` and `NO_AGENT` go.
  - The dispatch counter stays un-reset, as today: the screen's dispatches are bounded by the files to screen (`prompt_injection_screen.md` → `## No override`).
- [ ] **Entry.** Read the saved walk, as today. Then, in this order:
  - A saved `Interrupt` whose `binding` is `<screen_park>`:
    - any open top-level question (`read_open_questions`) makes it `park`, narrating `STILL_PARKED_LINE`, running nothing and writing nothing (`harness-runs/lessons.md` → "A park is left only by its answer");
    - none open, it is continued with its `resume_outcome`.
  - The existing `<ask>` rule is unchanged: a saved `Interrupt` at a function node, resuming at it, is continued only with an answered pair whose `setup_origin` is `(flow, node)`, and is otherwise `park`.
  - A saved `Call` is continued, as today.
  - Anything else, a saved `Dispatch` included, starts from the graph's start, so the screen's in-memory target is always set before a dispatch.
- [ ] **Exit.**
  - `Interrupt` with binding `<screen_park>` at a **function** node: the script wrote the park, so the host writes nothing and narrates `PARKED_LINE`. The result is `park`.
  - `Interrupt` with binding `<screen_park>` at the **dispatch** node is step 0's halt:
    - When an open question whose `raised_by` starts with `SCREEN_ORIGIN` already stands, it narrates `ALREADY_PARKED_NARRATION` and writes nothing.
    - Otherwise it writes one park through `run_records.write_park`, `raised_by=SCREEN_ORIGIN`, with the new `Final`s `SCREEN_HALT_TITLE` and `SCREEN_HALT_BODY`. Its one `## Q1` names the node and agent, quotes the node's `launch_result` reason (else `call_failures.NOT_CAPTURED`), and gives the likeliest fix: re-run once the cause is fixed, or run attended through the supervised `/devscene:branch-*` commands.
    - The result is `park`.
  - `Interrupt` with binding `<ask>` at a function node: unchanged (`_park`).
  - `Halt("undelivered")` writes the pause as `Halt("pause")` does and is `undelivered`. `SetupOutcome.kind` gains `"undelivered"`.
  - Every other exit stays the `UNBOUND_EXIT` fault.
  - Update the module docstring's rule, and drop *"The prompt-injection screen"* from its *"Deliberately not covered"*.
- [ ] **`MISSING_PROMPT_BODY`.** Keep the local bullet's instruction to commit the prompt to `{branch}` in the run copy, and add the settled reason: nothing else commits a new prompt, and a commit there reaches `{branch}` in the main checkout at the run's next commit or push.
- [ ] **Tests.** `test_setup_run.py` plants the fake screen script and fake commit wrapper (`tests/drive_scripts.py` → `plant_screen_script`, `plant_drive_scripts`) and, for the reviewer, a fake `claude` scenario (`tests/fake_claude.py` → `plant`). Its header's rule is rewritten to cover the screen. Every existing case keeps passing with `plan: clear`. New cases:
  - (a) a `screen` plan dispatches one reviewer whose recorded prompt is exactly the four-line block, writes the reply to the verdict file, records `SAFE`, runs the `ledger-flip --entry P0` commit and passes;
  - (b) an `UNSAFE` verdict is `park` with no host-written question;
  - (c) a relaunch with that question open is `park`, dispatching nothing and writing nothing;
  - (d) once the question is answered, the relaunch continues and passes;
  - (e) a reviewer `Failed("agent")` writes one halt park raised by `SCREEN_ORIGIN` and, on a second drive with the halt open, no second one;
  - (f) a passed edit to a tracked prompt is committed as `rescreened-input` with `--push`;
  - (g) **two files, two dispatches, each its own prompt.** `plan` lists two `screen` files with different paths. The drive dispatches the reviewer twice. The first recorded prompt names only the first path and the second names only the second. The ledger gains one `  - screened:` line per path, each with its own sha, and the drive passes. This is the case that catches a builder handing file 2 the prompt for file 1 (story index, Top risk 1).

  **What (a) and (g) need from their fakes**, beyond Task 5's fixed-output fake:
  - **A plan that ends.** Task 5's `plant_screen_script` prints one fixed `plan` output on every call, so a cycle that returns to `screen_plan` after each `SAFE` would never reach `plan: clear`. For (a) and (g), `test_setup_run.py` plants its own fake `prompt-injection-screen.sh` at the same `<scriptsDir>` path, after `plant_drive_scripts`. Its `plan` behaves like the real script, in the line shapes the real script's header states:
    - for each of its fixed files, it prints `safe <path> <sha>` when the ledger (`<stateDir>/flow_progress/<branch>_progress.md`) holds `  - screened: <path> sha256=<sha>`, and `screen <path> <sha>` otherwise;
    - it then prints `plan: screen <k>`, or `plan: clear` when no file is left.
    
    Its `verdict` prints the `SAFE` line Task 3's parser accepts for its `--path`, and removes its `--verdict-file`, as the real script does. It appends its argv to a record file in the test's temporary directory. This helper lives in `test_setup_run.py` because `drive_scripts.py` is Task 5's file.
  - **Every prompt kept.** `fake_claude.py`'s `argv_file` is rewritten on each run, so it keeps only the last prompt. For (g), the test's `claude` command prefix appends each run's argv to a JSON-lines file before it runs `fake_claude.py`, so both prompts can be read back in order.

  `test_engine_run.py` adds one case: a setup screen park ends the drive with `park` before the ledger check and the gate.

  The setup row now reads the reviewer's contract and its prompt block when it builds its executor, even on a drive whose `plan` is `clear`. So **every** suite that drives the setup row through a planted plugin must carry those files. Two suites plant their own plugin, and both gain the same three files, `agents/prompt-injection-reviewer.md`, `schemas/prompt-injection-reviewer.return.json` and `instructions/prompt_injection_screen.md`, copied from the source plugin as each already copies its planning files:
  - `test_run_driver_walk.py` → `_plant_plugin`;
  - `test_run_driver_control.py` → `_plant_plugin`. It copies only `.claude-plugin/plugin.json`, the planning core, the planning agents and their schemas today, and its header says every drive passes its setup row.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_run.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_control.py` passes.
- `grep -rn "_NoAgentExecutor\|NO_AGENT" devscene-flow-host/src` prints no hits. It searches recursively, so a leftover in `host/setup_run.py` is reported.
- `grep -rnE "(^|[^a-z])_contracts\(" devscene-flow-host/src` prints no hits. The character class before `_contracts` stops it matching the renamed `graph_contracts(`, so any hit is a leftover private definition or call.

**Deviations from plan:**

- The plan does not say that `FileDispatchCounter.increment` raises `RecordError` when `<stateDir>/.dispatch_counter` is missing. Because the counter stays un-reset, as the plan requires, the setup row's first reviewer dispatch needs that file to exist already. In a real run, the setup session's core `## Setup` step 5 writes it before the driver runs. So `test_setup_run.py` → `_plant` plants `0\n` there, as that session would. The source neither creates nor resets the file. A launch with no setup session ahead of the driver would fault at the first screen dispatch. Recorded for the end-of-branch reviewers.
- The plan names `ALREADY_PARKED_NARRATION` for a standing screen halt without saying what fills its `{node}` slot. It is filled with `SCREEN_ORIGIN`, the halt's `Raised by:` value, so the line reads "the park raised by prompt-injection-reviewer (prompt-injection screen) …".
