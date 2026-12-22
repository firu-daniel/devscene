### Task 9 — Add `run_review_complete_row`, with its re-entry rule

**Goal:** Make one call run a user-review round's completion step over its graph, doing the step again whenever a stopped drive did not commit it, and never staying parked on a question that is no longer there.

**Depends on:**

- Task 1: `cli/templates/scripts/flows/user_review_run_complete.graph.json`, function nodes `check` (`complete` to `write`, `incomplete` parks and resumes at `check`), `write` (`written` to `commit`, `nothing` and `not_written` to `tick`), `commit` (atomic with `write`; `not_committed` to `tick`) and `tick`, terminal `complete_end`.
- Task 5: `run_single_row(…, terminal_entry=…)`, the entry a failed check's park names.
- Task 8: `RunCompleteFunctions(*, repo_root, main_repo, state_dir, branch, environ, narrate, observations, engine=…)`.

**Why the two re-entry rules are needed.**

- A GitHub job's next checkout has the saved walk but not the uncommitted section, so a walk continued at `commit` would tick `R5` with no section. A walk continued at `write` or `tick` would rest on a check made before the stop. So while `HEAD`'s ledger keeps `R5` open, a saved `Call` at any of the three starts again at `check`; the script adds the section only where the file on disk lacks it.
- When an answered launch is stopped before the row runs (STOP, the kill switch), the watcher archives the pair. The saved walk is then an `Interrupt` with no open question and no answered pair, which `run_single_row` answers `park` for ever. Starting again at `check` is safe, because every node checks before it acts.

**Where this task stops.** Whether the row runs, where the drive hands off, and the working tree check are Tasks 11 and 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_complete_flow.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/review_complete_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py`
- `devscene-flow-host/tests/test_review_complete_run.py` (new)

**Work:**

- [ ] **The flow name.** `host/review_complete_flow.py` holds `REVIEW_COMPLETE_FLOW: Final = "user_review_run_complete"` and imports nothing from `devscene_flow_host`, with `host/review_digest_flow.py`'s docstring form.
- [ ] **The runner.** `host/review_complete_run.py` → `run_review_complete_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`. It discards this flow's walk alone (`host/graph_change.py` → `discard_walk`) in two cases: `host/single_row.py` → `uncommitted_call` holds over `"write"`, `"commit"` or `"tick"` with `ROUND_COMPLETE_ENTRY`, narrated `RERUN_LINE: Final = "D: the drive stopped before the round's section was committed; running the step again"`; or the saved action is an `Interrupt` at a function node, `host/row_walk.py` → `open_park_nodes` names none, and no answered pair raised by `<flow> <node>` plus `RAISED_BY_SUFFIX` is at the top level, narrated `RECHECK_LINE: Final = "D: the parked question is no longer open; running the step again"`. Then `run_single_row` with `RunCompleteFunctions(…, environ=request.environ, engine=USER_REVIEW_ENGINE)`, `RefusingExecutor("run complete")`, `host/run_complete_run.py` → `RUN_COMPLETE_PAUSE_PHASE` and `ALREADY_PARKED_NARRATION`, `reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, `terminal_entry=ROUND_COMPLETE_ENTRY` and `worked_in_this_drive`, so in a GitHub job the step's first call goes out whatever the time left only when no row ran before it in this drive.
- [ ] **`open_round_summary.py`.** The docstring says that the run driver's completion step, or an engine session, may leave the file modified. No code changes: the file is exempt while `R5c` is resolved and `R5` open in `HEAD`.
- [ ] **`test_review_complete_run.py`, the walks**, over the real graph, planted as `tests/test_review_digest_run.py` plants its row, every expected value a literal: a passing drive makes one `--artifact run-summary --flip R5 --push` call and ends `handed_off`; a failed check parks with one question raised by `user_review_run_complete check` that names `R5` as staying open, and writes no section; its answer with the cause cleared re-runs the check and lands the section, with the cause standing parks again; a refused tick parks and its answer re-runs the tick alone; an unanswered park runs nothing.
- [ ] **The same file, the re-entry rules**: a saved `Call` at `write`, at `commit` and at `tick` with `R5` open in `HEAD` each narrate `RERUN_LINE` and commit one section, also after the uncommitted file is removed; at `commit` with `R5` `[x]` in `HEAD` nothing is written and nothing narrated; a saved check park whose pair is under `answered/` narrates `RECHECK_LINE` and finishes; a STOP before `check` names `/devscene:branch-start-user-review-fix-autonomous`. The file opens *"The rule this file exists to enforce"* and leaves the phase table and whole drives to their suites.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_complete_run.py` passes.
- `git grep -n "devscene_flow_host" -- devscene-flow-host/src/devscene_flow_host/host/review_complete_flow.py` shows no import.
