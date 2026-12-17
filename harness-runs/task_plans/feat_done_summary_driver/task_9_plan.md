### Task 9 — Run the main checkout's `run-summary.sh write` and read its answer

**Goal:** Give the flow host one function that runs `bash <main_repo>/<scriptsDir>/run-summary.sh write <branch>` in the run copy, the summary writer the engine session runs, and reads its answer into a value. The run-complete step (Task 10) then writes the same file the engine session writes, by the same script and never by an agent.

**Story-wide facts this task acts on.**
- Task prompt *Decided*: *"the summary file is written by a script, never an agent, and is the same file the engine session writes when the driver is not in use."*
- The flow host cannot import `devscene_run_report`: that package depends on this one (`.claude/context/conventions.md` → `## The layers`). So the summary is reached as a process, through its shipped launcher, as an adopter reaches it.
- A function's scripts and trusted paths come from the main checkout, never the run copy (`.claude/context/devscene-flow-host.md` → `## Errors`). The precedent is `host/screen_calls.py` → `SCREEN_SCRIPT`, which resolves `main_repo / read_config(main_repo).scripts_dir / SCREEN_SCRIPT`.
- `run-summary.sh write <branch>`'s contract (`cli/templates/scripts/run-summary.sh` header; `devscene-run-report/README.md` → `## The command line`):
  - Run from the repository root, it prints `written: <path>` or `unchanged: <path>` as its first stdout line, then the task-run section verbatim, and exits `0`.
  - Exit `1` is a refusal and `2` a fault, each with one `run-summary: <cause>` line on stderr and nothing on stdout.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/summary_script.py` (new).
- `devscene-flow-host/tests/test_summary_script.py` (new).

**Work:**

- [ ] `summary_script.py`: a `host` module with a *"The rule:"* docstring naming the script's contract above, and *"Deliberately not covered"*: committing the file, and what the summary says.
  - `SUMMARY_SCRIPT: Final = "run-summary.sh"`, `WRITE_VERB: Final = "write"`, and the two first-line prefixes `WRITTEN_PREFIX: Final = "written: "` and `UNCHANGED_PREFIX: Final = "unchanged: "`.
  - `def summary_script_path(main_repo: Path) -> Path`.
  - `class SummaryScriptError(Exception)`, its message one line naming the call and its cause.
  - `@dataclass(frozen=True) class SummaryAnswer`, fields `path: str` (the repo-relative path after the prefix), `written: bool` (`True` for `written: `), `section: tuple[str, ...]` (the stdout lines after the first, verbatim).
- [ ] `summary_script.py` → `async def write_summary(main_repo: Path, worktree: Path, branch: str, environ: Mapping[str, str]) -> SummaryAnswer`:
  - Run `asyncio.create_subprocess_exec("bash", str(summary_script_path(main_repo)), WRITE_VERB, branch, cwd=worktree, env=dict(environ), stdout=PIPE, stderr=PIPE)`, with a fixed argument vector and no shell.
  - Exit `0` with a first line carrying neither prefix is a `SummaryScriptError` worded `run-summary.sh write exited 0 with no written: or unchanged: line`.
  - Any non-zero exit is a `SummaryScriptError` worded `run-summary.sh write exited <rc>: <stderr's first non-empty line, or "no message">`.
  - An `OSError` from launching propagates.
- [ ] `tests/test_summary_script.py`, opening with *"The rule this file exists to enforce"*. Plant a main checkout under `tmp_path` with a `devscene.config.json` naming `scriptsDir` and an executable fake `run-summary.sh` that appends its argv and working directory to a record, then answers as each case plants. Cases:
  - `written: s/run_summaries/feat_x.md` plus two section lines: `SummaryAnswer("s/run_summaries/feat_x.md", True, (<line 1>, <line 2>))`, the argv `write feat_x` and the working directory the run copy.
  - `unchanged: …`: `written=False`.
  - Exit 2 with `run-summary: the flow host is not provisioned (x): run …`: the error message literal.
  - Exit 1 with empty stderr: `… exited 1: no message`.
  - Exit 0 with a first line of `hello`: the no-prefix message.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_summary_script.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n "shell=True\|create_subprocess_shell" devscene-flow-host/src/devscene_flow_host/host/summary_script.py` prints nothing.

- **Deviations from plan:** `write_summary` also passes `stdin=asyncio.subprocess.DEVNULL` and, on `asyncio.CancelledError`, kills and awaits the child before re-raising, as `host/screen_calls.py` → `_run` does.
  - **Assumption:** a non-zero exit's message keeps stderr's first line verbatim, its `run-summary: ` prefix included, since the plan says "stderr's first non-empty line" and its exit-2 case names no stripping; reversible by one `removeprefix`.
