### Task 5 — Add `ScreenFunctions` and bind the six screen functions into `SETUP_FUNCTIONS`

**Goal:** Bind the six function nodes Task 1's graph declares to one engine-parameterised `FunctionHost`, `ScreenFunctions`. Compose it into `SetupFunctions` and `SETUP_FUNCTIONS`, so the `task_setup` graph's functions are all provided. Give every planted drive a fake screen script, so existing drives keep passing once the setup graph screens.

**Depends on:**

- **Task 1.** The function names, node ids and outcomes are exactly:
  - `screen_plan` → `clear` | `screen` | `unsafe`;
  - `screen_park` → `parked` | `discarded` | `clear`;
  - `screen_verdict` → `safe` | `parked` | `discarded` | `absent`;
  - `record_screened` → `recorded` | `absent` (`recorded` routes to `commit_screened`);
  - `commit_screened` → `committed` | `landed_wrong` (`committed` routes to `screen_plan`);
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
  - `host/commit_points.py` → `commit_artifact(wrapper, worktree, kind, …, entry=, paths=, push=)`, `landed_wrong_reason` and `commit_wrapper_path`, and its two existing errors: `CommitRefLockError` (wrapper exit 4) and `CommitPointError` (any other exit but 0 and 3).

**Where this layer stops.** These functions run one effect each and report an outcome. Where the drive enters, how the reviewer is dispatched, and what is done with a `parked` or `<screen_park>` exit belong to **Task 7** (`host/setup_run.py`). The reviewer's prompt and the verdict file's contents belong to **Task 6**, which reads the same `ScreenState` this task defines.

**The constructor keywords this task adds, and what Task 7 does with them.** `SetupFunctions` gains `main_repo: Path | None = None`, `engine: str = "task"` and `screen_state: ScreenState | None = None`. A `None` `main_repo` means `repo_root`, and a `None` `screen_state` builds a fresh `ScreenState()`. The defaults exist so that the one existing caller, `host/setup_run.py` → `run_setup` (`SetupFunctions(repo_root=worktree, state_dir=state_dir, branch=branch)`), still satisfies the signature and type-checks when this task lands, without this task editing that file. **Task 7** owns `setup_run.py` and passes all three keywords explicitly.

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
  - `SCREEN_FUNCTIONS: Final[Mapping[str, str]]` is the step-mode table: `screen_plan` → `clear`, `screen_park` → `parked`, `screen_verdict` → `safe`, `record_screened` → `recorded`, `commit_screened` → `committed`, `commit_rescreened` → `clean`.
  - `ScreenFunctions(*, repo_root, main_repo, state_dir, branch, engine, state)` implements `provides` and `async run(call)`. An unknown function raises `LookupError`.
  - The docstring opens with *"The rule:"*. It states the per-function contract below, the failure mapping below, and that the scripts and the wrapper come from the main checkout. Its *"Deliberately not covered"* names two residuals. One is `pis_park_write`'s own ordering on a crash between its re-ask write and its answer removal. The other is a process crash between `record_screened` and `commit_screened`: the next launch restarts at the graph's start, `plan` then reports `clear`, and the line stays uncommitted until the next `ledger-flip` commit carries the ledger file.
- [ ] **`screen_functions.py`: the six functions.** Each runs exactly one effect, checks before it acts, and is safe to run again.
  - **Failure mapping**, the same as `host/planning_functions.py`'s. Every anticipated failure becomes a `NodeResult`, which the graph routes to `<ask>` resuming at the node:
    - `CommitRefLockError` (wrapper exit 4) becomes `Failed("infra", <its message>)`, left to GraphScene's attempt rules;
    - any other `CommitPointError`, a `ScreenCallError` or a `RecordError` becomes `Failed("agent", <its message>)`;
    - `CommitRefLockError` is caught before `CommitPointError`, as `planning_functions.py` orders its `except` clauses;
    - any other exception propagates.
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
  - **`record_screened`**, one effect: the ledger write.
    - With no `state.safe`, it answers `absent`.
    - Otherwise it calls `append_screened_line`. Its check-before-write makes a re-run a no-op. Either return value (`True` written, `False` already there) answers `Completed("recorded")` and clears `state.safe`.
    - It commits nothing.
    - An engine with no `SCREEN_ENTRIES` row answers `recorded`. `append_screened_line` writes nothing for it.
  - **`commit_screened`**, one effect: the ledger commit.
    - It reads **no** `ScreenState`. Its only input is the engine's `SCREEN_ENTRIES` id, so a drive resumed after an answered park, with a fresh `ScreenState()`, still makes the commit from what is on disk.
    - It always commits with `commit_artifact(commit_wrapper_path(main_repo), repo_root, "ledger-flip", entry=<the engine's SCREEN_ENTRIES id>, push=False)`. Exit 3, nothing to commit, counts as done.
    - `landed_wrong_reason` that is not `None` answers `Completed("landed_wrong", <reason>)`. Otherwise it answers `Completed("committed")`.
    - An engine with no `SCREEN_ENTRIES` row answers `committed` and calls nothing.
  - **`commit_rescreened`.**
    - It runs `run_plan`. A summary other than `clear` answers `changed`.
    - Otherwise it calls `modified_tracked_paths` over the `safe` lines' paths. None found answers `clean`.
    - Otherwise it calls `commit_artifact(…, "rescreened-input", paths=<those paths>, push=True)`, which answers `committed`, or `landed_wrong` with its reason.
- [ ] **`setup_functions.py`.**
  - `SETUP_FUNCTIONS` becomes `{CHECK_TASK_PROMPT: PRESENT_OUTCOME, **SCREEN_FUNCTIONS}`.
  - `SetupFunctions`'s constructor gains the keywords `main_repo: Path | None = None`, `engine: str = "task"` and `screen_state: ScreenState | None = None`, the contract **Task 7** calls explicitly. A `None` `main_repo` resolves to `repo_root`, and a `None` `screen_state` to a fresh `ScreenState()`. It delegates every `SCREEN_FUNCTIONS` name to one `ScreenFunctions` it builds over the resolved values. `check_task_prompt` is unchanged.
  - The defaults keep `host/setup_run.py`'s existing three-keyword call valid, so this task leaves that file, which is **Task 7**'s, untouched.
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
  - `record_screened` called twice writes the line once, both `recorded`, and records no wrapper argv;
  - `commit_screened` over a fresh `ScreenState()`, after a ledger line was appended, records the `ledger-flip --entry P0` argv and answers `committed`. This is the answered-park re-run;
  - `commit_screened` with the fake wrapper exiting 3 answers `committed`;
  - `commit_rescreened` passes `--path` per modified tracked path and `--push`;
  - a fake screen script exiting 2 becomes `Failed("agent", …)`;
  - a fake commit wrapper exiting 1 under `commit_screened` and under `commit_rescreened` becomes `Failed("agent", …)` carrying the wrapper's message, and nothing propagates out of `run`;
  - a fake commit wrapper exiting 4 becomes `Failed("infra", …)`.
  - **Deviations from plan:** `plant_screen_script` takes the scripts directory (`bin_dir`), not the checkout root, matching `plant_drive_scripts(bin_dir, …)`, which is the caller that plants it and is given only that directory. It also takes `park_exit` and `verdict_exit` beside `plan_exit`, so a test can plant `verdict: UNSAFE`'s exit 1; every `{path}` in a planted stdout is replaced with the call's `--path`. In `screen_functions.py`, a `safe` `VerdictResult` with no sha (which `run_verdict` never returns) raises `ScreenCallError`, so it maps to `Failed("agent")` instead of being asserted away.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_functions.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_functions.py` passes.
- The whole-tree `commands.typecheck` run the unit makes anyway (`unit_loop_core.md` → `## The test-run rule` point 2) reports nothing at `host/setup_run.py`. Its unchanged `SetupFunctions(...)` call satisfies the widened signature.
- `set(SETUP_FUNCTIONS)` equals the six `vocabulary.functions` names of `cli/templates/scripts/flows/task_setup.graph.json` plus `check_task_prompt`, read by hand against Task 1's graph.
