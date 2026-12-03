### Task 5 — Add `ScreenFunctions` and bind the five screen functions into `SETUP_FUNCTIONS`

**Goal:** Bind the five function nodes Task 1's graph declares to one engine-parameterised `FunctionHost`, `ScreenFunctions`. Compose it into `SetupFunctions` and `SETUP_FUNCTIONS`, so the `task_setup` graph's functions are all provided. Give every planted drive a fake screen script, so existing drives keep passing once the setup graph screens.

**Depends on:**

- **Task 1.** The function names, node ids and outcomes are exactly:
  - `screen_plan` → `clear` | `screen` | `unsafe`;
  - `screen_park` → `parked` | `discarded` | `clear`;
  - `screen_verdict` → `safe` | `parked` | `discarded` | `absent`;
  - `record_screened` → `recorded` | `absent` | `landed_wrong`;
  - `commit_rescreened` → `committed` | `clean` | `changed` | `landed_wrong`.

  Every function's own failure is GraphScene's failure outcome `error` (`host/call_failures.py` → `FAILURE_OUTCOME`).
- **Task 3.** `host/screen_calls.py` provides:
  - `screen_script_path(main_repo)`;
  - `run_plan(script, worktree, branch, engine) -> ScreenPlan(summary, lines)`, each line `PlanLine(kind, path, sha)`;
  - `run_park(...) -> ParkResult(parked, discarded)`;
  - `run_verdict(..., path=, verdict_file=) -> VerdictResult(kind, path, sha, question)`;
  - `verdict_file_path(state_dir, branch)`;
  - `ScreenCallError`.
- **Task 4.** It provides:
  - `host/screen_record.py` → `append_screened_line(repo_root, state_dir, branch, engine, *, path, sha) -> bool` and `SCREEN_ENTRIES`;
  - `records/worktree_status.py` → `modified_tracked_paths(repo_root, paths)`;
  - `host/commit_points.py` → `commit_artifact(wrapper, worktree, kind, …, entry=, paths=, push=)`, `landed_wrong_reason` and `commit_wrapper_path`.

**Where this layer stops.** These functions run one effect each and report an outcome. Where the drive enters, how the reviewer is dispatched, and what is done with a `parked` or `<screen_park>` exit belong to **Task 7** (`host/setup_run.py`). The reviewer's prompt and the verdict file's contents belong to **Task 6**, which reads the same `ScreenState` this task defines.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/drive_scripts.py`
- `devscene-flow-host/tests/test_screen_functions.py` (new)
- `devscene-flow-host/tests/test_setup_functions.py`

**Work:**

- [ ] **`screen_functions.py`: the names.**
  - `ScreenTarget(path: str, sha: str)` is a frozen dataclass.
  - `ScreenState` is a plain mutable holder kept for one drive, with `target: ScreenTarget | None` and `safe: ScreenTarget | None`, both `None` at construction.
  - `SCREEN_FUNCTIONS: Final[Mapping[str, str]]` is the step-mode table: `screen_plan` → `clear`, `screen_park` → `parked`, `screen_verdict` → `safe`, `record_screened` → `recorded`, `commit_rescreened` → `clean`.
  - `ScreenFunctions(*, repo_root, main_repo, state_dir, branch, engine, state)` implements `provides` and `async run(call)`. An unknown function raises `LookupError`.
  - The docstring opens with *"The rule:"*. It states the per-function contract below and that the scripts and the wrapper come from the main checkout. Its *"Deliberately not covered"* names the residual of `pis_park_write`'s own ordering on a crash between its re-ask write and its answer removal.
- [ ] **`screen_functions.py`: the five functions.** Each runs one effect, checks before it acts, and is safe to run again. A `ScreenCallError` or a `RecordError` becomes `Failed("agent", <one-line message>)`.
  - **`screen_plan`.**
    - It runs `run_plan`.
    - It sets `state.target` to the first `screen` line's `(path, sha)` when the summary is `screen`, else `None`, and clears `state.safe`.
    - It answers `Completed(<summary>)`.
  - **`screen_park`.**
    - When `records/clarifications.py` → `read_open_questions` returns any question, it answers `Completed("parked")` and writes nothing. That is the decided check-before-write: the watcher launches no drive while a question is open, so an open one was written by this launch.
    - Otherwise it runs `run_plan`. A summary other than `unsafe` answers `clear`.
    - Otherwise it runs `run_park`: any `parked` path answers `Completed("parked", <last parked path>)`, and only `discarded` paths answer `discarded`.
  - **`screen_verdict`.**
    - With no `state.target`, or no verdict file at `repo_root / verdict_file_path(...)`, it answers `absent`.
    - Otherwise it runs `run_verdict` with `path=state.target.path`.
    - `safe` sets `state.safe` and clears `state.target`. `parked` answers with the question as its detail. `discarded` is `discarded`.
  - **`record_screened`.**
    - With no `state.safe`, it answers `absent`.
    - Otherwise it calls `append_screened_line`, then always commits with `commit_artifact(commit_wrapper_path(main_repo), repo_root, "ledger-flip", entry=<the engine's SCREEN_ENTRIES id>, push=False)`. Exit 3, nothing to commit, counts as `recorded`.
    - `landed_wrong_reason` that is not `None` answers `Completed("landed_wrong", <reason>)`.
    - On `recorded`, it clears `state.safe`.
    - An engine with no `SCREEN_ENTRIES` row answers `recorded` and calls nothing.
  - **`commit_rescreened`.**
    - It runs `run_plan`. A summary other than `clear` answers `changed`.
    - Otherwise it calls `modified_tracked_paths` over the `safe` lines' paths. None found answers `clean`.
    - Otherwise it calls `commit_artifact(…, "rescreened-input", paths=<those paths>, push=True)`, which answers `committed`, or `landed_wrong` with its reason.
- [ ] **`setup_functions.py`.**
  - `SETUP_FUNCTIONS` becomes `{CHECK_TASK_PROMPT: PRESENT_OUTCOME, **SCREEN_FUNCTIONS}`.
  - `SetupFunctions`'s constructor gains the keywords `main_repo: Path`, `engine: str` and `screen_state: ScreenState`, the contract **Task 7** calls. It delegates every `SCREEN_FUNCTIONS` name to one `ScreenFunctions` it builds over those values. `check_task_prompt` is unchanged.
  - Update the docstring's rule and its *"Deliberately not covered"*.
  - Update `test_setup_functions.py` for the widened table and constructor.
- [ ] **`drive_scripts.py`.**
  - Add `plant_screen_script(root, record_dir, *, plan="plan: clear", plan_exit=0, park=..., verdict=...)`. It plants an executable fake `prompt-injection-screen.sh` under the checkout's `<scriptsDir>`. The fake prints the stdout and exit set per verb, each in the shape the real script's header states. A `verdict` call removes the `--verdict-file` it was given, as the real one does.
  - The fake appends its argv to its **own** record file in `record_dir`, read by a new `screen_record(record_dir)`, and never to `drive_record`'s. Existing suites that assert the exact `drive_record` call sequence therefore see no new line.
  - `plant_drive_scripts` plants it too, with its `plan: clear` default, so every existing drive suite's planted main checkout carries it and passes its setup row with no dispatch.
  - Update the module's docstring rule.
- [ ] **`test_screen_functions.py`.** The header opens *"The rule this file exists to enforce"*. Through the fake screen script and the fake commit wrapper (`drive_scripts.py`), one case per outcome of each function asserts the outcome, the detail and the recorded argv. At least these cases:
  - `screen_park` with an open question writes nothing and calls no verb;
  - `screen_verdict` with no target is `absent` and calls nothing;
  - `record_screened` called twice commits once and then finds exit 3, both `recorded`;
  - `commit_rescreened` passes `--path` per modified tracked path and `--push`;
  - a fake exiting 2 becomes `Failed("agent", …)`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_functions.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_functions.py` passes.
- `set(SETUP_FUNCTIONS)` equals the five `vocabulary.functions` names of `cli/templates/scripts/flows/task_setup.graph.json` plus `check_task_prompt`, read by hand against Task 1's graph.
