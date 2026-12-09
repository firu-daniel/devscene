### Task 14 — Add the Run gates row to the task engine's `PHASE_TABLES`, with the own-entry hand-off

**Goal:** Make the run driver walk the Run gates row after Phase C2. Teach the engine two things it lacks: a row may hand the engine session off at its **own** still-open entry, which is `G` on a `fail`, an `in-session` answer or a G.0 arm past G.1; and no row runs while an earlier open entry that no row owns precedes it, so the gates never run before QA's `E`.

**Depends on:**
- **Task 4**: `records/ledger.py` → `RUN_GATES_ENTRY = "G"`.
- **Task 11**: check 15 has the `task_run_gates` graph to load, and `CORE_FOR_FLOW` holds it.
- **Task 12**: `host/run_gates_run.py` → `run_gates_row(RunGatesRequest) -> RunGatesOutcome(kind: StopKind, consumed: tuple[int, ...], next_entry: str | None)`. `RunGatesRequest` takes `branch`, `worktree`, `main_repo`, `state_dir`, `graph`, `log_path`, `formatter`, `observations`, `narrate`, `environ` and `scratch`. `next_entry` is `"G"` when the walk ended with `G` still `[ ]`, and `None` after the tick.
- **Task 13**, which drove the row end to end before it joins the table.

**Where this layer stops.** The watcher's launch decision is Task 5's, and the prose is Tasks 3, 15, 16 and 17's. This task wires the row into the engine and the command only.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (docstring only)
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`, `test_run_driver_walk.py`, `test_run_driver_control.py`

**Work:**

- [ ] **`host/phases.py`.** Add `RUN_GATES_PHASE: Final = Phase("task_run_gates", (RUN_GATES_ENTRY,), "[gates-drive] ")`, and append it to `PHASE_TABLES["task"]` after `SKEPTIC_REVIEW_PHASE`. The flow name and narration are byte-identical to Task 2's graph and Task 12's runner. The module docstring's *"Deliberately not covered"* becomes *"the task engine's ids from `E` on but `G`, and `D`"*.
- [ ] **`host/engine_run.py` — the runner and the own-entry hand-off.**
  - `_RowResult` gains `next_entry: str | None = None`.
  - `_run_gates_row(request, phase, state_dir)` builds `RunGatesRequest` from the `EngineRequest` with `request.narrator(phase.narration)`, and calls `run_gates_row`. It joins `_ROW_RUNNERS` under `RUN_GATES_PHASE.flow`.
  - `_resolved` answers the gates row through a new `_run_gates_resolved(walker, worktree, state_dir, branch) -> bool`. It is true only when **both** hold:
    - `G`'s mark, read from `read_ledger_entries` as `_drive` reads the marks, is in `RESOLVED_VALUES`;
    - the row's saved walk holds no self-park. That is the check `host/planning_entry.py` → `planning_resolved` makes through `_self_park`: the saved step, from `host/re_entry.py` → `current_step`, is not an `Interrupt` at a `FunctionNode` with `resume == node`. A `ValueError` from `current_step` reads as no saved walk, as `planning_entry._saved` reads it. Restate the predicate here rather than importing the private `_self_park`.

    The graph parks after `G` is already `[x]` (`flip` on `landed_wrong`, `push` on `push_held` or `error`), so a parked row must reach its runner whatever `G`'s mark says. Task 12's runner then continues or re-parks it (`harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as "all done""*, *"A park is left only by its answer"*).
  - In `_drive`, a `handed_off` result whose `next_entry` is set returns at once with `EngineOutcome("handed_off", next_entry=…)`, narrated with `HANDOFF_NARRATION` under `DRIVE_NARRATION`. It never restarts the table, so step 7's ended-row fault is not reached.
  - Step 8's owner fault is unchanged for every other path.
- [ ] **`host/engine_run.py` — the unowned-open-entry rule.**
  - Before running an unresolved row, read the ledger. If an open entry precedes the row's first entry in ledger order and no table row owns it (`owning_phase` is `None`; `P0`, which the setup row writes, is not counted), hand off at the first such entry, narrated as step 8 does.
  - Today that entry is only ever `E` before `G`. Every earlier row's preceding entries are row-owned.
  - Restate the module docstring's numbered rule with this as a step between 6 and 7, and with the own-entry hand-off in step 6.
- [ ] **`tests/test_phases.py` and `tests/test_engine_run.py`.**
  - The task table's expected tuple gains `Phase("task_run_gates", ("G",), "[gates-drive] ")` last, and `table_graph_files` gains its graph. Literals only.
  - In `test_engine_run.py`, a fake gates runner covers five cases:
    - next entry `G` → the drive returns `next: G` with no restart;
    - tick → the table restarts, the row reads resolved, and the drive hands off at `D`;
    - `G` `[x]` with a saved `Interrupt` at `push` (resuming at `push`) → the gates runner is called, and the drive does not hand off at `D`;
    - `E` open before `G` → hand-off at `E` with the gates runner never called;
    - `E` `[-]` → the gates row runs.
  - Existing expectations for a ledger with every row resolved now pass through the gates row's `resolved` line.
- [ ] **Check 15 and the `devscene-run-driver` suites.**
  - In `tests/test_core_agreement.py`, load `_FLOWS / "task_run_gates.graph.json"` into every graphs mapping the phase-table cases pass. The missing-graph case's expected findings gain `tables.task[6]` with `phase-table: flow 'task_run_gates' has no graph to check`, as a literal. The shipped-table case still reports nothing.
  - Add `task_run_gates` to each flow list the three `test_run_driver_*.py` files plant. Their expected `[run-drive] phase task_run_gates: resolved` line follows the skeptic row's wherever a drive walks every row.
  - Their header lists, and `commands/run_driver.py`'s docstring narration list, gain `[gates-drive] ` for the Run gates row.

**Verification:**

- Each changed suite passes on its own:
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py`
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py`
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py`
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py`
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py`
  - `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_control.py`
- The story index's third `Top risks:` entry is the gates running before QA. The `E`-open case shows the drive hands off at `E`.

**Deviations from plan:**
- The three `test_run_driver_*.py` ledgers gain a `- [x] G.      Run gates passed` line after `E`, as `autonomous_pause_and_ledger.md` → `### 1.3 Templates` orders it. Without a `G` line the gates row reads unresolved and runs, so the expected `phase task_run_gates: resolved` line the plan asks for needs it.
- `P0` is excluded from the unowned-open-entry rule through `host/screen_record.py` → `SCREEN_ENTRIES[engine][0]`, not a new literal. That table is the existing owner of the setup row's screen entry id.
- The step numbers in `engine_run.py`'s module docstring are renumbered: the new rule is step 7, the ended-row fault step 8 and the final hand-off step 9. Step 9 now cites the step-8 fault.
- **Assumption:** the fake gates runner replaces `engine_run.run_gates_row` through `pytest`'s `monkeypatch.setattr`. This suite had used `monkeypatch` only for environment variables, and `.claude/context/devscene-flow-host.md` → `## Not determined` leaves open whether a mocking aid is admitted. The alternative is the real runner over `fake_launcher`, which `tests/test_run_gates_drive.py` already covers. This is reversible: only the test helper `_fake_gates` changes.
- **Assumption:** a row whose first entry has no line in the ledger has nothing preceding it, so the unowned-open-entry rule never fires for that row. This is reversible: it is one guard in `_unowned_open_entry`.
