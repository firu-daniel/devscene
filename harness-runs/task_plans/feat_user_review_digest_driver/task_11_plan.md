### Task 11 — Add the round's digest row to the user-review phase table, and hold its graph to the agreement checks

**Goal:** Make the run driver walk a round's digest row after its observations row, hand off at `R5` once `R5c` is ticked, never repeat a resolved step, not park on a digest an unfinished step left modified, and hold the new graph to the checks every shipped graph passes.

**Depends on:**

- Task 1: the graph file `user_review_clarification_digest.graph.json`, whose three functions are the task graph's.
- Task 6: `records/ledger.py` → `REVIEW_DIGEST_ENTRY` (`"R5c"`). A round's closing entries are, in order, `R5d`, `R5s`, `R5o`, `R5c`, `R5`.
- Task 8: `host/review_digest_flow.py` → `REVIEW_DIGEST_FLOW` (`"user_review_clarification_digest"`), a leaf module; and in `host/review_digest_run.py`, `run_review_digest_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome` and `unfinished_digest_paths(repo_root, state_dir, branch) -> tuple[str, ...]`, the digest's path while `HEAD`'s ledger has `R5o` resolved and `R5c` open, else `()`.
- Task 9: `reopen_uncommitted_tick`, which `run_engine` already calls, now reopens `R5c` too.
- Task 10, after which the round statistics and observations harnesses plant `R5c` `[x]`.

**Where this task stops.** Whole drives are Tasks 12 and 13.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] **The row.** `REVIEW_DIGEST_PHASE: Final = Phase(REVIEW_DIGEST_FLOW, (REVIEW_DIGEST_ENTRY,), "[rounddigest-drive] ")`, last in `PHASE_TABLES["user_review"]`. `host/phases.py` imports the flow name from `host/review_digest_flow.py`, never from `host/review_digest_run.py`, which reaches `host/phases.py` back. The prefix has no hyphen before `-drive`, because the watcher's log window colours only `[<letters>-drive]`. The docstring's list of ids with no row becomes the task engine's `E`, and the user-review engine's `R4`, `R5d` and `R5`. `commands/run_driver.py`'s docstring names the prefix after `[roundobs-drive] `.
- [ ] **`engine_run.py`.** `_run_review_digest_row` passes `worked_in_this_drive=request.row_ran`, returns the kind and the consumed pairs with no `next_entry`, and is registered in `_ROW_RUNNERS`. `_resolved` answers the row with `_function_row_resolved(…, REVIEW_DIGEST_ENTRY, call_is_open=True)`. `_left_by_an_earlier_drive` ends with `unfinished_statistics_paths(…)` where that names any and `unfinished_digest_paths(…)` otherwise, never a fix unfinished. The module docstring's steps 3 and 6 and `EngineRequest`'s docstring name the row, `R5c` and the paths beside the observations' and statistics'.
- [ ] **The agreement checks.** In `tests/core_agreement.py`, `CORE_FOR_FLOW` gives `REVIEW_DIGEST_FLOW` `plugin/instructions/clarification_digest_instructions.md` and `_FUNCTION_TABLES` gives it `CLARIFICATION_DIGEST_FUNCTIONS`, its docstring naming the graph. In `test_core_agreement.py`, the graph joins `_real_graphs()` and each explicit graph mapping; the real graph gives no finding; a copy whose `tick` sends `landed_wrong` to `digest_end` gives exactly the `function-park-resumes` finding; the row-with-no-graph case gains `tables.user_review[6]`.
- [ ] **`test_phases.py` and `test_run_driver_command.py`.** The table has seven rows and their graph files, `R5c` is owned by the new row, and `R0`, `R4`, `R5d` and `R5` have none. The finished round's digest flow list and expected log gain the flow after `user_review_improvement_observations`.
- [ ] **`test_engine_run.py`**, with the row's runner replaced as the round observations cases replace theirs: `R5o` `[x]` and `R5c` open, the row runs, told no row ran, and a fake ticking `R5c` hands off `R5`; after the observations row in the same drive it is told one ran; `R5c` `[x]` with no saved walk, it does not run; with a walk saved at `commit`, as a call or as its park, it runs; it is handed the request's fields. The setup row is handed the digest's path with `R5o` resolved and `R5c` open, and `()` with `R5c` resolved. A modified committed digest does not park the setup row in the first state and parks it in the second. An `R5c` tick on disk alone is open again before the setup row runs. A round case whose drive now reaches the row gets its fake and expects `R5`. The task-engine cases keep their expectations.

**Deviations from plan:** The implementer created `devscene-flow-host/tests/core_agreement.py.probe` by mistake; it holds one blank line and nothing uses it. Its `rm` was refused by the run's permission mode, so the file is still on disk, untracked, and is to be deleted, not committed.

**Verification:**

- `tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_core_agreement.py` and `tests/test_run_driver_command.py` each pass on their own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "REVIEW_DIGEST_PHASE" -- devscene-flow-host/src` shows the definition, the table and `engine_run.py`'s uses.
- `git grep -n "review_digest_run" -- devscene-flow-host/src/devscene_flow_host/host/phases.py` prints nothing.
