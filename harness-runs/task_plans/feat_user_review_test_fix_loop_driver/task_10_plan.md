### Task 10 — Hand the round's Run gates row an unfinished test fix

**Goal:** On the next launch after a stop, a pause, the kill switch, an API overload or a lost session in the middle of a round's test fix, the setup row's working-tree check must not park on the edits and review files the fix left. The round's Run gates row must be told the fix is unfinished, so it restores and makes the fix again whole.

**Depends on:**

- Task 7: `host/open_review_gates.py` → `unfinished_gate_fix(repo_root: Path, state_dir: str, branch: str, number: int) -> bool`.
- Task 9: `host/review_gates_run.py` → `run_review_gates_row(request: RowRequest, *, worked_in_this_drive: bool, fix_unfinished: bool = False, read_process_table=…) -> RowOutcome`.

**Where this layer stops.** The engine reads and hands on one fact; restoring is Task 9's through `start_round_fixes`. The task engine's table and its Run gates row are unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_left_by_an_earlier_drive`: after `unfinished_update_paths` names none, `unfinished_gate_fix(worktree, state_dir, branch, number)` true returns `((WHOLE_TREE,), True)`; otherwise the paths are `unfinished_gate_paths` as today. The `True` lands in the existing `EngineRequest.fix_unfinished` fact. The round's fixes row cannot run then, since `R3` is resolved in `HEAD` whenever `RG` is reached.
- [ ] `_run_review_gates_row`: pass `fix_unfinished=request.fix_unfinished` beside `worked_in_this_drive=request.row_ran`.
- [ ] Docstring: step 3's user-review list gains the test-fix check in its place, and the `EngineRequest` docstring's `fix_unfinished` sentence says it is handed to the round's Run gates row too.
- [ ] `test_engine_run.py`, new cases:
  - With `RG` open in `HEAD`, round 1's test fix plan committed with an open entry, and the open-fix record naming `Finding 1 of gate round 1 of user-review round 1`, a modified file outside the state directory does not park the setup row, and the round's Run gates row is handed `fix_unfinished=True`.
  - With no record and no evidence, the same modified file parks as today.
  - With `RG` ticked in `HEAD`, the record changes nothing.
  - The existing cases stay unchanged and pass.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.

- **Deviations from plan:** `_left_by_an_earlier_drive` reads a `RecordError` from `unfinished_gate_fix` as `False` and falls through to `unfinished_gate_paths`. Without it the existing case `test_a_round_gate_index_left_modified_while_rg_is_open_does_not_park` failed: its committed gate index has no `## Phase 2 Readiness — Ordered Fix List` section, so `unfinished_fix` → `read_committed_readiness` raised `RecordError` before any row ran, and the plan requires the existing cases to pass unchanged.
  - **Assumption:** an index `unfinished_fix` cannot read shows no started test fix, and the round Run gates row reads that index itself. This is reversible: if the error should propagate, remove the `try`, and change that existing case's fixture to a readiness-shaped index.
  - `_fake_round_gates` in `test_engine_run.py` now accepts `fix_unfinished` and records it only when the caller passes an `unfinished` list. This was needed because the engine now passes the keyword. Existing callers and their assertions are unchanged.
  - The configured `bash scripts/typecheck.sh` and the single-file test command were run through the absolute path of each wrapper, because the Bash cwd had moved to `devscene-flow-host/` and the relative form was refused.
