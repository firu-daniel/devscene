### Task 10 — Add the run-complete step's functions: check, write, commit and tick

**Goal:** Implement the four function nodes of the run-complete graph as one GraphScene `FunctionHost`, `RunCompleteFunctions`, with `RUN_COMPLETE_FUNCTIONS`, the table of their step-mode outcomes. The step checks completion, writes the run summary by script, commits it with `D` ticked in one pushed commit, and ticks `D` alone when there is nothing to commit, the write failed or the commit did not land.

**Depends on:**
- **Task 1**: `records/ledger.py` → `RUN_COMPLETE_ENTRY` (`"D"`). `host/commit_points.py` → `flip_ledger_entry` accepts it. `host/entry_ticks.py` → `PUSH_PROBLEMS` has its entry, so `tick_entry(RUN_COMPLETE_ENTRY, …)` and `report_push(RUN_COMPLETE_ENTRY, …)` work.
- **Task 2**: the graph `cli/templates/scripts/flows/task_run_complete.graph.json`.
  - Functions `check_run_complete`, `write_run_summary`, `commit_run_summary` and `tick_run_complete`.
  - `check`: `complete` → `write`; `incomplete` → `<ask>` resuming at `check`.
  - `write`: `written` → `commit`; `nothing` and `not_written` → `tick`.
  - `commit`: `committed` → end; `not_committed` → `tick`.
  - `tick`: `committed` → end; `landed_wrong` → `<ask>`.
  - Every `error` → `<ask>` resuming at the node.
- **Task 7**: `host/completion_check.py` → `check_completion(repo_root, state_dir, branch) -> CompletionCheck` (`.passed`; `.unresolved`, `(id, text)` pairs; `.disagreements`, each with `.phase` and `.entries`) and `completion_detail(check) -> str`. A `RecordError` propagates from it.
- **Task 8**: `host/run_complete_park.py` → `INCOMPLETE_OUTCOME` (`"incomplete"`). `function_failure_park` words the park from `Completed(INCOMPLETE_OUTCOME, detail=…)`.
- **Task 9**: `host/summary_script.py` → `async write_summary(main_repo, worktree, branch, environ) -> SummaryAnswer` (`.path`, `.written`, `.section`), raising `SummaryScriptError` for any non-zero exit or a malformed first line, and an `OSError` when it cannot launch.

**Story-wide facts this task acts on.**
- Task prompt *Decided*: *"the summary and the run-complete tick land in one commit. Writing or committing the summary is best-effort: a failure is logged and the entry is still ticked, never parked; only a failed completion check leaves it open."*
- The run summary's Outcome line counts every entry except `D` (Task 18), so a summary written before this step's commit reads ready.
- A port keeps every output the original produced (`harness-runs/lessons.md` → *"A port keeps every output the original produced"*). The engine session printed the summary's section as its Done summary, so this step narrates it into the run log.
- The commit wrapper comes from the main checkout (`commit_wrapper_path(main_repo)`). The commit kind `run-summary` stages only `<state_dir>/run_summaries/<branch>.md`, plus the ledger under `--flip` (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py` (new).
- `devscene-flow-host/tests/test_run_complete_step.py` (new).

**Work:**

- [ ] `run_complete_step.py`: module docstring in `host/clarification_digest_step.py`'s shape. *"The rule:"* covers one bullet per function below, then that every cause is flattened by `one_line`, that the wrapper comes from the main checkout, and that an unknown function raises `LookupError`. *"Deliberately not covered"*: the walk, its exits and its park (the row runner's), the check's predicate (`host/completion_check.py`) and the summary's content (`run-summary.sh`).
  - Constants:
    - The four function names, as `host/clarification_digest_step.py` spells its own: `CHECK_RUN_COMPLETE = "check_run_complete"`, `WRITE_RUN_SUMMARY = "write_run_summary"`, `COMMIT_RUN_SUMMARY = "commit_run_summary"` and `TICK_RUN_COMPLETE = "tick_run_complete"`. Task 12 imports `TICK_RUN_COMPLETE` into check 14's owed-park table and names `COMMIT_RUN_SUMMARY` in check 14's docstring, so keep these identifiers.
    - `COMPLETE_OUTCOME = "complete"`, and `WRITTEN_OUTCOME`, `NOTHING_OUTCOME` and `NOT_WRITTEN_OUTCOME` (`"written"`, `"nothing"`, `"not_written"`).
    - `RUN_COMPLETE_FUNCTIONS = {check: COMPLETE_OUTCOME, write: WRITTEN_OUTCOME, commit: COMMITTED_OUTCOME, tick: COMMITTED_OUTCOME}` as a `MappingProxyType`, and `RUN_SUMMARY_ARTIFACT = "run-summary"`.
    - The narration lines `INCOMPLETE_LINE = "D: the run is not complete: {ids}"`, `NOT_WRITTEN_LINE = "D: the run summary was not written: {cause}"`, `NOT_COMMITTED_LINE = "D: the run summary was not committed: {cause}"`, `NOT_PUT_BACK_LINE = "D: the run summary was not put back: {cause}"` and `SUMMARY_COMMITTED_LINE = "D: run summary committed: {sha} {subject}"`.
  - `RunCompleteFunctions(*, repo_root, main_repo, state_dir, branch, environ: Mapping[str, str], narrate, observations)` with `provides` and `run`.
- [ ] `check_run_complete`:
  - Run `check_completion` through `asyncio.to_thread`.
  - `passed` is `Completed(COMPLETE_OUTCOME)`.
  - Otherwise narrate `INCOMPLETE_LINE`, its `ids` every unresolved id then every disagreement's `phases.<name>`, joined by `, `, and return `Completed(INCOMPLETE_OUTCOME, detail=completion_detail(check))`.
  - A `RecordError` or `OSError` is `Failed("agent", <one-line cause>)`, which the graph's `error` edge parks at `check`.
- [ ] `write_run_summary`:
  - Await `write_summary(main_repo, repo_root, branch, environ)`.
  - On success, narrate each `answer.section` line verbatim, then return `WRITTEN_OUTCOME` when the file at `records/run_reports.py` → `run_summary_path(repo_root, state_dir, branch)` exists and differs from `records/git_tracked.py` → `committed_bytes`, else `NOTHING_OUTCOME`.
  - Any `Exception` is `NOT_WRITTEN_LINE`, one `silent-failure` observation (`"The run summary was not written"`, the cause, cost `"the branch has no run summary for this run"`) and `NOT_WRITTEN_OUTCOME`.
- [ ] `commit_run_summary` and `tick_run_complete`, mirroring `host/clarification_digest_step.py` → `_commit`, `_not_committed` and `_put_back_committed` with this artifact:
  - The commit is one `commit_artifact_retrying(wrapper, repo_root, RUN_SUMMARY_ARTIFACT, flip=RUN_COMPLETE_ENTRY, push=True)`.
  - A commit as asked, or nothing-to-commit, is `log_landed(SUMMARY_COMMITTED_LINE, …)` and `COMMITTED_OUTCOME`.
  - A `CommitPointError`, `RecordError`, `OSError` or `landed_wrong_reason` is `NOT_COMMITTED_LINE`, one `silent-failure` observation (`"The run summary was written but not committed"`) and `NOT_COMMITTED_OUTCOME`. The summary then goes back to `HEAD`'s bytes when `HEAD` holds it. After a ref lock, one more `commit_artifact(…, RUN_SUMMARY_ARTIFACT, push=False)` with no flip stages them. A summary `HEAD` does not hold stays on disk and staged, since no wrapper call can clear it. Its later `D` tick commit carries it, which is accepted. A put-back failure is `NOT_PUT_BACK_LINE` alone.
  - `report_push(RUN_COMPLETE_ENTRY, …)` after either commit.
  - `tick_run_complete` is `tick_entry(RUN_COMPLETE_ENTRY, …)`, a `CommitPointError` or `RecordError` being `commit_failure(error)`.
- [ ] `tests/test_run_complete_step.py`, opening with the header `.claude/context/conventions.md` → `## The testing bar` requires: a module docstring beginning *"The rule this file exists to enforce"*, stating the four functions' rules the cases hold, with *"Deliberately not covered"*: the walk and the park (Task 11's `tests/test_run_complete_run.py`). In `tests/test_clarification_digest_step.py`'s fixture shape: a run copy with a planted ledger and `devscene.config.json`, a main checkout carrying a logging fake `commit-on-branch.sh` with planted answers, and a fake `run-summary.sh` that writes `<state>/run_summaries/feat_x.md` and prints its answer. Cases:
  - `RUN_COMPLETE_FUNCTIONS` keys equal the shipped graph's `vocabulary.functions`.
  - Check passes: `complete`. Check with `Ds` open: `Completed("incomplete", detail=…)` and the narrated line, as literals.
  - Write: `written` with each section line narrated; `nothing` for a summary equal to `HEAD`'s; exit 2: `not_written`, the narrated cause and one observation.
  - Commit: argv `--artifact run-summary --flip D --push`, `committed`; exit 1: `not_committed`, with an untracked summary kept; a lasting ref lock on a tracked summary: three calls then a `--artifact run-summary` call with no flip and no push, the file back to `HEAD`'s bytes.
  - Tick: argv `--artifact ledger-flip --entry D --push`; a refused tick is a `Failed`.
  - Set `BACKOFF_ENV` to `0` with `monkeypatch` in ref-lock cases. Write expected values as literals.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_complete_step.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- Read the module back: no path but `check`'s `incomplete` and a function's outright failure leaves `D` unticked once the walk ends.
