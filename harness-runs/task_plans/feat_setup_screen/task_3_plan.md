### Task 3 — Add `host/screen_calls.py`, the screen script's verbs run and parsed fail-closed

**Goal:** Give the flow host one module that runs the main checkout's `prompt-injection-screen.sh` verbs `plan`, `park` and `verdict` for one branch and engine. It reads each verb's documented output into plain values and turns every undocumented outcome into one error. This is the driver's form of `plugin/instructions/prompt_injection_screen.md` step 0: fail closed on anything else. The module also becomes the single owner of the screen's origin literal and of the verdict file's path.

**Where this layer stops.** This module runs a verb and reports what it printed. It decides no routing: which graph outcome each result becomes is **Task 5**'s (`host/screen_functions.py`). Writing the verdict file is **Task 6**'s (`host/screen_dispatch.py`, through `verdict_file_path` below). The ledger record is **Task 4**'s.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screen_calls.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`: import `SCREEN_ORIGIN` from its new owner
- `devscene-flow-host/tests/test_screen_calls.py` (new)

**Work:**

- [ ] **`screen_calls.py`: the names.** The module docstring opens with *"The rule:"*, which names the script's header sections **PLAN**, **PARK**, **VERDICT** and **EXIT CODES** as what it reads as, and closes with *"Deliberately not covered"*. It defines these `Final`s and functions, the exact contract Tasks 4–7 import:
  - `SCREEN_SCRIPT = "prompt-injection-screen.sh"`, and `screen_script_path(main_repo: Path) -> Path`, which returns `main_repo / read_config(main_repo).scripts_dir / SCREEN_SCRIPT`. It is the main checkout's copy, never the run copy's, as `commit_points.commit_wrapper_path` resolves the wrapper.
  - `SCREEN_ORIGIN = "prompt-injection-reviewer (prompt-injection screen)"`, moved here from `host/planning_entry.py`. That module now imports it from here, and its `_writer_pairs` behaviour is unchanged.
  - `SCREEN_AGENT = "prompt-injection-reviewer"`.
  - `branch_fold(branch: str) -> str`: every character outside `A-Za-z0-9_-` replaced by `_`.
  - `verdict_file_path(state_dir: str, branch: str) -> str`: the repo-relative POSIX path `<state_dir>/scratch/prompt-injection-screen-<branch_fold>/verdict.md`, as the plugin's step 3 spells it.
  - `ScreenCallError(Exception)`, whose message is one line naming the verb, the exit status and the last stdout line, or else the stderr cause line.
- [ ] **`screen_calls.py`: the three calls.** Each is `async` and runs one fixed argument vector with no shell: `bash <script> <verb> --repo <worktree> --branch <branch> --engine <engine> …`, working directory the worktree, stdout and stderr captured. On `asyncio.CancelledError` the child is killed and awaited, and the cancellation is re-raised, as in `commit_points.commit_artifact`.
  - `run_plan(script, worktree, branch, engine) -> ScreenPlan`.
    - It accepts exit 0 or 1 whose last line is `plan: clear`, `plan: screen <k>` or `plan: unsafe <k>`.
    - `ScreenPlan` is frozen, with `summary: Literal["clear", "screen", "unsafe"]` and `lines: tuple[PlanLine, ...]`.
    - Each `PlanLine` is frozen, with `kind: Literal["safe", "unsafe", "screen"]`, `path: str` and `sha: str`, read from the `safe <path> <sha>`, `unsafe <path> <sha> …` and `screen <path> <sha>` lines in order. `hit` lines are skipped.
    - Exit 0 with summary `unsafe`, or exit 1 with any other summary, is a `ScreenCallError`.
  - `run_park(script, worktree, branch, engine) -> ParkResult`.
    - It accepts exit 0 whose output lines are only `discarded: <path>` and `parked: <path>`, at least one of them.
    - `ParkResult` holds `parked: tuple[str, ...]` and `discarded: tuple[str, ...]`, each in output order.
  - `run_verdict(script, worktree, branch, engine, *, path, verdict_file) -> VerdictResult`. It passes `--path <path> --verdict-file <verdict_file>` and accepts:
    - exit 0 whose last line is exactly `verdict: SAFE <path> sha256 <64 lowercase hex>` **with the printed path equal to `path`**: `VerdictResult(kind="safe", path, sha)`;
    - exit 1 whose last line is `parked: <q>`: `kind="parked"`, with `question` set to `<q>`;
    - exit 1 whose last line is `discarded: <a>`: `kind="discarded"`.
  - Every other exit, last line or shape raises `ScreenCallError`. An `OSError` launching `bash` propagates.
- [ ] **`test_screen_calls.py`.** The header opens *"The rule this file exists to enforce"*. The cases run the **real shipped script**, read-only input copied from `cli/templates/scripts/prompt-injection-screen.sh` and `cli/templates/scripts/lib/harness-run-lib.sh`, planted under `tmp_path` as a fake main checkout's `<scriptsDir>`, against a planted worktree with its own `devscene.config.json` and task prompt. Per `harness-runs/lessons.md` → *"test with the values its producer actually emits"*, they assert at least:
  - a clean prompt gives `screen` with its sha;
  - a prompt whose sha is already recorded under `P0` gives `clear` with a `safe` line;
  - a prompt carrying `<!--` gives `unsafe`, and `run_park` returns one `parked:` path;
  - `run_verdict` over a planted `{"outcome":"SAFE"}` reply gives `safe` with the file's sha;
  - an `UNSAFE` reply gives `parked`;
  - a missing verdict file raises `ScreenCallError`.

  Pure cases cover `branch_fold` (`feat/a.b` → `feat_a_b`) and `verdict_file_path`. Every expected value is a literal written from the script's header. A case skips, with its reason, where `jq` or a SHA-256 tool is missing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_calls.py` passes.
- `grep -rn '"prompt-injection-reviewer (prompt-injection screen)"' devscene-flow-host/src` finds the literal once, in `host/screen_calls.py`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` are clean for the new module.

**Deviations from plan:** Two checks added under the plan's "every other … shape raises `ScreenCallError`", both read off the script's header: `run_plan` also refuses a summary whose `<k>` is not the count of its kind's lines (and `clear` with any `screen` or `unsafe` line), and refuses an `unsafe` line ending in neither ` prescan` nor ` recorded question_<n>.md`; `run_verdict`'s exit-1 case also requires the first line to be `verdict: UNSAFE`, as `pis_verdict` prints it. `VerdictResult` is `(kind, path, sha=None, question=None)`, the field set Task 5 names; `discarded` carries only `kind` and the given `path`. The planted `devscene.config.json` carries `defaultBranch`, which `read_config` requires.
