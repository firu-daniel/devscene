### Task 8 — Hand the gates row the agent CLI fields and hold its pending answer pairs in `run_engine`

**Goal:** Let the engine run the Run gates row's sessions by passing it the same agent CLI, plugin and session fields a loop row gets. When a drive parks, report the gates row's pending answer-mode pairs on the `held:` line, so the watcher leaves them at the top level for the re-run of G.2 that will deliver them.

**Depends on:** Task 7. `RunGatesRequest` gains `plugin_dir: Path`, `plugin_dir_added: bool`, `command: tuple[str, ...]`, `shared_args: tuple[str, ...]`, `venv: Path | None` and `scratch: Path`, meaning what `host/loop_run.py` → `LoopRequest`'s fields of those names mean. `run_gates_row` consumes a delivered pair only once G.3's commit lands, so on a park before that the pair is neither consumed nor yet reported anywhere. Task 3: `resolve_gate_round(...).pairs`, non-empty only on arm `answer`, with `TASK_GATE_KEY`.

**Where this layer stops.** This task changes only how `host/engine_run.py` calls the row and fills `held`. The row's own walk, parks and `consumed` are Task 7's. The watcher's handling of `held:` is unchanged, and so is `PLANNING_DRIVER_REVIEW_ENTRIES`: `G` already launches the driver, and any answered driver-raised park relaunches it (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_answered_park`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_run_gates_row`: pass `plugin_dir`, `plugin_dir_added`, `command`, `shared_args`, `venv` and `scratch` from the `EngineRequest`, taking each from the same request field `_run_loop_row` takes it from for `LoopRequest`.
- [ ] `_held`: when the Run gates row's graph is in `graphs`, add the index of every `resolve_gate_round(worktree, state_dir, branch, TASK_GATE_KEY).pairs` pair, read once the drive has stopped, less `consumed`. Do this beside the loop rows' `UnitAnswers.kept()` and the review rows' `pending_review_answers`, ascending and without duplicates. A `RecordError` from the reader propagates, as the existing readers' do. On every kind but `park`, `held` stays `()`, as the docstring's *"Deliberately not covered"* states for `stop` and `kill-switch`.
- [ ] Docstring: in the rule's `held` paragraph, add the Run gates row's pending answer pairs. Correct step 6's description of the Run gates row, which now hands off at `G` only on G.0's `fix` arm, `in-session` or the round cap.
- [ ] `tests/test_engine_run.py`, extending its Run gates cases. A drive whose gates row parks on an `answer` tree (planted index tracked, no entry, one answered pair naming it, and the fake writer returning `questions`) reports that pair's index in `held` and not in `consumed`. A drive on a `run` tree holds nothing for the gates row.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
- `git grep -n "RunGatesRequest(" -- devscene-flow-host/src` shows one construction, in `engine_run.py`, passing all six new fields.
