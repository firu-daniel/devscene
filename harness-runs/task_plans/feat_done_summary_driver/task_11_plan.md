### Task 11 — Add the run-complete row's runner and drive it over the real graph

**Goal:** Add `run_run_complete_row`, one drive of the `task_run_complete` row's walk through `host/single_row.py` → `run_single_row`, as `host/clarification_digest_run.py` does for the digest row. Prove it over the shipped graph:
- a passing check ends with the summary and the `D` tick in one commit;
- a failing check parks with `D` open and no summary;
- a failed write or a refused commit still ticks `D`;
- an answered check park re-runs the check.

**Depends on:**
- **Task 2**: the graph `cli/templates/scripts/flows/task_run_complete.graph.json`, nodes `check`, `write`, `commit` and `tick`.
- **Task 10**: `host/run_complete_step.py` → `RunCompleteFunctions(*, repo_root, main_repo, state_dir, branch, environ, narrate, observations)`, whose functions answer as follows:
  - `check`: `complete`, or `Completed("incomplete", detail=<lines>)`.
  - `write`: `written`, `nothing` or `not_written`. It narrates each section line, and on a failure narrates `D: the run summary was not written: <cause>`.
  - `commit`: one `--artifact run-summary --flip D --push` commit, `committed` or `not_committed`, narrating `D: the run summary was not committed: <cause>` on a refusal.
  - `tick`: one `--artifact ledger-flip --entry D --push` commit.
- **Task 8**: a park at `check` with outcome `incomplete` is worded by `host/run_complete_park.py` → `incomplete_park`. Its title is `The completion check found the run not complete at check`, and its body quotes the detail and ends `## Q1 — Re-run the completion check?`.

This task wires the runner and tests the walk. It owns no function and no park text. Adding the row to the phase table is **Task 14's**.

**Story-wide facts this task acts on.**
- The graph dispatches no agent, so its executor is `host/single_row.py` → `RefusingExecutor`, never built.
- The home directory and the environment come from the request (`RowRequest.environ`), never this process's.
- *Done when*: a run whose ledger has an open entry before run-complete, or whose recorded phase settings differ from the live ones, leaves run-complete open and parks, writing no summary. A summary write that fails, or a summary commit that is refused, still ticks run-complete, and that is logged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_complete_run.py` (new).
- `devscene-flow-host/tests/test_run_complete_run.py` (new).

**Work:**

- [ ] `run_complete_run.py`, modelled line for line on `host/clarification_digest_run.py`:
  - `RUN_COMPLETE_PAUSE_PHASE: Final = "D"`.
  - `ALREADY_PARKED_NARRATION: Final = "D: the park raised by {node} is still unanswered; not run again"`.
  - `async def run_run_complete_row(request: RowRequest) -> RowOutcome`, calling `run_single_row` with `RunCompleteFunctions(repo_root=request.worktree, main_repo=request.main_repo, state_dir=request.state_dir, branch=request.branch, environ=request.environ, narrate=request.narrate, observations=request.observations)`, `executor=lambda _sessions: RefusingExecutor("run complete")`, that pause phase and that narration.
  - A docstring with *"The rule:"* and *"Deliberately not covered"* in the digest runner's words, adapted.
- [ ] `tests/test_run_complete_run.py`, opening with *"The rule this file exists to enforce"*, over the real graph read only. Model its fixture on `tests/test_clarification_digest_run.py`: a run copy on `feat_x` whose ledger has every entry resolved, `D` open, and a `- phases:` line matching the planted `devscene.config.json`; a main checkout carrying a fake `commit-on-branch.sh` that makes real git commits of the `run-summary` and `ledger-flip` paths, ticking under `--flip`; and a fake `run-summary.sh` that writes `harness-runs/run_summaries/feat_x.md` and prints `written: …` and a two-line section, unless a marker makes it exit 2.
- [ ] Cases for the passing and failing check:
  - Passing check: `handed_off`. `HEAD`'s subject is `chore: Add run summary for feat_x`, and `HEAD` carries both the summary and the ledger with `- [x] D.`. No `chore: Flow progress D for feat_x` commit exists, and both section lines are narrated.
  - `Ds` open: `park`, `D` still `[ ]`, no summary file. One question raised by `task_run_complete check (script-driven planning)`, whose body names `Ds`.
  - Recorded `docs=false` with live `docs: true`: `park`, the body naming `phases.docs` and `Dd`.
- [ ] Cases for best-effort failures and the resume:
  - Summary script exits 2: `handed_off`, `HEAD`'s subject `chore: Flow progress D for feat_x`, `D` `[x]`, and the `not written` line narrated.
  - Wrapper refusing `run-summary`: the same, with the `not committed` line.
  - A check park answered after the ledger is fixed: the next run re-runs `check` and ends `handed_off`, with the pair's index in `consumed`.
  - Set `BACKOFF_ENV` to `0` with `monkeypatch`. Write every expected value as a literal.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_complete_run.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
