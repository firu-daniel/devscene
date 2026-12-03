### Task 5 — Add the setup table and the `check_task_prompt` function

**Goal:** Give the host the setup row's table and its function host. `host/phases.py` gains `SETUP_TABLES`, one setup row per engine, the task engine's being `task_setup`. A new `host/setup_functions.py` binds the graph's one function, `check_task_prompt`, which answers `present` or `missing` from the task prompt's presence in the worktree.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/task_setup.graph.json` with flow `task_setup`. Its function node `check_task_prompt` has the outcomes `present` → the terminal node `setup_done` (which takes the `end` binding `<setup_done>`), `missing` → `<ask>` resuming at itself, and `error` → `<ask>` resuming at itself. This task binds exactly those names.

**Where this task stops.** `check_task_prompt` decides and writes nothing: it is a router with no effect. The park a `missing` leads to is written by **Task 7** (`host/setup_run.py`), which also composes `SetupFunctions` into a walk. Holding the graph to `SETUP_FUNCTIONS` is **Task 6's** `core_agreement.py` work. Running the setup rows in every drive is **Task 8's**.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/test_setup_functions.py` (new)
- `devscene-flow-host/tests/test_phases.py`

**Work:**

- [ ] `setup_functions.py` exports:
  - the constants `CHECK_TASK_PROMPT: Final = "check_task_prompt"`, `PRESENT_OUTCOME: Final = "present"` and `MISSING_OUTCOME: Final = "missing"`;
  - `SETUP_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType({CHECK_TASK_PROMPT: PRESENT_OUTCOME})`, keyed by function with each function's step-mode outcome, as `host/planning_functions.py` → `FUNCTIONS` is;
  - `task_prompt_path(repo_root, state_dir, branch) -> Path`, which renders `host/agent_prompts.py` → `PROMPT_PATH_TEMPLATE` (imported from its owner, never retyped);
  - `class SetupFunctions`, a GraphScene `FunctionHost`. Its constructor takes `*, repo_root: Path, state_dir: str, branch: str`. `provides(function)` is `function in SETUP_FUNCTIONS`. `async run(call)` raises `LookupError` for a function it does not provide. For `check_task_prompt` it returns `Completed(PRESENT_OUTCOME)` when the path is a regular file (`Path.is_file()`), else `Completed(MISSING_OUTCOME, <the path relative to repo_root, POSIX form>)`.

  The module docstring's *"The rule:"* names the command's step 4 (`plugin/commands/branch-start-plan-autonomous.md` → step 4, "Confirm the task prompt exists") and states that the function has no effect, so a re-run is always safe. It reads the prompt from the worktree because the prompt is the run's own input, not a trust input. *"Deliberately not covered"* lists the park, the run-mode parse and the screen.
- [ ] `phases.py`:
  - **The row.** `TASK_SETUP_PHASE: Final = Phase("task_setup", (), "[setup-drive] ")`.
  - **The table.** `SETUP_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = MappingProxyType({"task": (TASK_SETUP_PHASE,)})`, holding the same keys as `PHASE_TABLES`.
  - **The flow set.** `SETUP_FLOWS: Final = frozenset(phase.flow for rows in SETUP_TABLES.values() for phase in rows)`.
  - **Docstring.** The rule adds: a setup row owns no ledger entry, runs on every launch before the ledger is read, and its graph file follows the same `<flows>/<flow>.graph.json` rule. `table_graph_files` is unchanged and is called by Task 8 over `setup + table`.
- [ ] `test_setup_functions.py`: under `tmp_path`, assert:
  - with the prompt planted at `state/task_prompts/feat_x_task_prompt.md`, `check_task_prompt` is `Completed("present")`;
  - with it absent, `Completed("missing", "state/task_prompts/feat_x_task_prompt.md")`;
  - with a directory at that path, `missing`;
  - `provides` holds only for `check_task_prompt`;
  - an unknown function raises `LookupError`.

  Drive the async calls with `asyncio.run` inside synchronous tests. Every expected value is a literal.

  The header opens with *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`; `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*). It states the rule: `check_task_prompt` has no effect, and answers `present` only for a regular file at `PROMPT_PATH_TEMPLATE`'s rendered path, and `missing` with that repo-relative path otherwise. Its *"Deliberately not covered"* names the park, which `tests/test_setup_run.py` (Task 7) covers.
- [ ] `test_phases.py`: assert `SETUP_TABLES["task"] == (Phase("task_setup", (), "[setup-drive] "),)`, that `set(SETUP_TABLES) == set(PHASE_TABLES)`, and that `SETUP_FLOWS == frozenset({"task_setup"})`. Also assert that `table_graph_files(Path("/repo/scripts/flows"), SETUP_TABLES["task"] + PHASE_TABLES["task"])` lists `task_setup` first, then `task_plan_writing`, each at its `.graph.json` path.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_functions.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` pass.
- `git grep -n 'task_prompts' -- devscene-flow-host/src` shows the template spelled only in `host/agent_prompts.py`.
