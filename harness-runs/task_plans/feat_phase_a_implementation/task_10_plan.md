### Task 10 — `run_engine` resolves and runs a loop row; row `A`'s `LoopRow`

**Goal:** `run_engine` can run a unit-loop row: each row is resolved by its own flow's check — `planning_resolved` for the planning row, `loop_resolved` over the row's `LoopRow` for a loop row — and a loop row runs through a `_ROW_RUNNERS` adapter over `run_entry_loop` and `act_on_loop_exit`. Row `A`'s parameters are declared once, in a new module.

**Depends on:**
- Task 7: `LoopRow` has a last field `ledger_entry: str | None = None`; `records/ledger.py` → `IMPLEMENTATION_ENTRY == "A"`; `loop_entry.loop_resolved(walker, repo_root, state_dir, branch, row)` holds only when the index is all `[x]` **and** the row's ledger entry is resolved.
- Task 9: `loop_run.LoopOutcome` has `consumed: tuple[int, ...]`, the answered-pair indices the drive delivered.
- Task 1's graph `cli/templates/scripts/flows/task_implementation.graph.json` (flow `task_implementation`), which the tests load read-only.

**Where this task stops.** It does **not** add the row to `host/phases.py` → `PHASE_TABLES` and does not edit `host/phases.py` at all — Task 12 does, defining `IMPLEMENTATION_PHASE = Phase(IMPLEMENTATION_FLOW, (IMPLEMENTATION_ENTRY,), "[impl-drive] ")` from the names this task exports. `run_engine` already takes its table from `EngineRequest.table`, so this task's tests pass a table holding a loop row without touching `PHASE_TABLES`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_rows.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` — docstring only (`host/loop_run.py`'s docstring is Task 9's, which already pointed its adapter item at `host/engine_run.py`)
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `host/loop_rows.py`, docstring stating its rule (each loop row's parameters, the cells of `plugin/instructions/unit_loop_core.md` → `## Substitution table`'s row, declared once): `IMPLEMENTATION_FLOW: Final = "task_implementation"`; `TASK_ROW: Final = LoopRow(row="A", index="{state_dir}/story_plans/{branch}_story_plan.md", detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md", word="Task", heading_in_index=False, commit_unit="task", findings_folder=None, review_first_line="Review the in-progress task.", unit_label="Task {k}", implementer_extras="Story index: {state_dir}/story_plans/{branch}_story_plan.md", ledger_entry=IMPLEMENTATION_ENTRY)`; `LOOP_ROWS: Final[Mapping[str, LoopRow]] = MappingProxyType({IMPLEMENTATION_FLOW: TASK_ROW})`. It imports `host/entry_loop.py` and `records/ledger.py` only — never `host/phases.py`, which will import it.
- [ ] `engine_run.py`: replace the one `planning_resolved` call (step 6) with a per-flow resolved check — `planning_resolved` for `PLANNING_PHASE.flow`, `loop_resolved(walker, worktree, state_dir, branch, LOOP_ROWS[flow])` for a flow in `LOOP_ROWS` — a flow with neither a runner nor a check staying the `NO_RUNNER` `ValueError`. Add `_run_loop_row(request, phase, state_dir)`: a `LoopRequest` from the `EngineRequest`'s fields with `graph=request.graphs[phase.flow]`, `narrate=request.narrator(phase.narration)` and `row=LOOP_ROWS[phase.flow]`; `run_entry_loop`; then `act_on_loop_exit(outcome, row=…, graph=…, repo_root=request.worktree, main_repo=request.main_repo, state_dir=state_dir, branch=request.branch, observations=request.observations, narrate=…, now=datetime.now(UTC))`; return `_RowResult(kind, outcome.consumed, () if outcome.sessions is None else outcome.sessions.rows)`. Register it in `_ROW_RUNNERS` for every flow in `LOOP_ROWS`.
- [ ] Update `engine_run.py`'s docstring rule (step 6 names each row's resolved check; *"Pins and rows for later phases"* narrows to rows still without one) and the *"Deliberately not covered"* item in `loop_exits.py` that names *"The `_ROW_RUNNERS` adapter that calls this function: each phase's own item"* — it now exists, as `host/engine_run.py` → `_run_loop_row`.
- [ ] `tests/test_engine_run.py`, with a table `(PLANNING_PHASE, Phase(IMPLEMENTATION_FLOW, (IMPLEMENTATION_ENTRY,), "[impl-drive] "))` and the two graphs loaded from `cli/templates/scripts/flows/`, planted in the suite's existing style (read its helpers and fake `claude` first): planning resolved and a two-task story index with `A` `[ ]` — the loop row runs both units through the fake implementer, ticks `A`, and the drive hands off the ledger's next open entry, narrating `hand-off: next <entry>`; a run whose index is all `[x]` and `A` `[x]` narrates `phase task_implementation: resolved` and runs no session; a loop row whose implementer returns `blocker` returns `park`; and an answered `implement` park's index appears in `EngineOutcome.consumed`.
- [ ] Keep every existing `test_engine_run.py` case passing unchanged: a planning-only table behaves byte-for-byte as before.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, the four new cases included.
- `host/phases.py` is untouched by this task.
