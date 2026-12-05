### Task 16 — Describe the time check and the per-entry loop in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` state what this branch added to the flow host:
- the boundary time check and the planning row's `budget` stop on the command line's wire;
- the modules that make it up;
- the per-entry loop a phase's item wires, and how it is wired.

The README is the package's own document of record, cited by its conventions document (`.claude/context/devscene-flow-host.md`).

**Depends on:** Tasks 4–15, as built.
- **Time check.** `host/time_budget.py` holds `DEADLINE_ENV`, `DISPATCH_SECONDS`, `CALL_SECONDS`, `TimeBudget`, `BoundaryRule` and `EverySet`. `FileRunSignals.pause_requested(pending)` checks PAUSE before the budget, and a row's first stopping point is exempt from the budget.
- **Budget stop.** The planning row stops with `budget`, and `devscene-run-driver` prints `stopped: budget` with status `3`.
- **Loop records and commit.** `records/readiness.py` and `HarnessConfig.layers` (Task 8); `commit_unit` (Task 9).
- **Loop host pieces.** `host/entry_loop.py`: `LoopRow`, `EntryLoopFunctions` with the progress guard, `UnitBoundary` and `UnitNotes`. `host/loop_prompts.py` with `host/loop_templates/`. `host/loop_entry.py`, `host/loop_run.py` → `run_entry_loop`, and `host/loop_exits.py` → `act_on_loop_exit`.
- **Canonical shape.** `tests/entry_loop_graph.py`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## The command line`: the run driver's status-`3` kinds gain `budget`, with one sentence. The planning row stops with it before a set that does not fit the time left before `HARNESS_JOB_DEADLINE_EPOCH`. It writes the pause record a PAUSE writes, and a row's first set always goes out. Nothing stops on time where the variable is unset or not a run of digits.
- [ ] The host-module listing that names `FileRunSignals`, `kill_switch_present`, `FileDispatchCounter`, `planning_limits` and `MAX_CONCURRENT_DISPATCHES` gains `host/time_budget.py` and the loop modules above, each with one clause naming what it owns. The records listing gains `records/readiness.py` and `HarnessConfig.layers`.
- [ ] A new **The boundary time check.** paragraph under `## What it reads, answers and keeps`. It states:
  - where the deadline comes from;
  - what a dispatch and a call are estimated to need, and the sources of those figures (the measured 95th percentile, and the stated, unmeasured call allowance);
  - that a `BoundaryRule` picks the stopping points, `EverySet` for planning and setup and `UnitBoundary` for a loop;
  - that PAUSE is checked before the budget;
  - the first-stopping-point exemption, and why: a chained job always makes progress;
  - that a local watcher run never carries the variable.
- [ ] A new **The per-entry loop.** paragraph in the same section. It states:
  - the loop's shape and routes, citing `tests/entry_loop_graph.py` as the block a phase copies;
  - that the unit is always the committed index's first `[ ]` entry and the layer is the `layer` counter;
  - the progress guard;
  - that PAUSE and the time check wait for the unit's commit;
  - the resume rule `decide_loop_entry` applies;
  - what a phase's item adds: its graph file, its `PHASE_TABLES` row and its `_ROW_RUNNERS` adapter over `run_entry_loop` and `act_on_loop_exit`;
  - what stays open: delivering an answered escalation's text to the implementer.

**Verification:**

- Every module, function and constant the new text names exists under that name in `devscene-flow-host/src/devscene_flow_host/` or `devscene-flow-host/tests/`. `grep -n` each name and find it.
- The README names no estimate as measured other than the dispatch figure, whose source it cites (`.claude/context/conventions.md` → `## Documents of record`).

- **Deviations from plan:** The **Records.** paragraph said `read_config` reads `stateDir`, `scriptsDir` and `phases` "only", false since Task 8; it now names `layers` and states `HarnessConfig.layers` and `read_readiness` there too, beside the listings the plan named. The **The per-entry loop.** paragraph also names `loop_resolved` as the row's resolved check a phase's item wires, since `run_engine` calls `planning_resolved` for every row today (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *A new engine row*).
