### 2. The first fix after fix planning starts even when it does not fit the job's remaining time

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (`run_entry_loop`) — "budget=TimeBudget(read_deadline(request.environ)),"; and `devscene-flow-host/src/devscene_flow_host/host/run_control.py` (`FileRunSignals.pause_requested`) — "first = not self._answered_a_stopping_point"
**Class:** Wrong behaviour
**Failure:** If the run driver finishes a round's fix planning with less time left than the first fix needs, then it starts that fix anyway instead of stopping with `stopped: budget`.

**Problem.** The task prompt's "Done when" says: "In a GitHub job, the driver stops cleanly before a fix that does not fit the job's remaining time, and the next job continues from there."

`FileRunSignals` exempts the first stopping point it is asked about from the time check. Each row builds its own `FileRunSignals`, so the exemption is per row, not per drive. It exists so that a chained job always makes progress (`docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop`). When the fix-planning row has already run agents in the same drive, the job has made its progress, yet the fix row's first fix is exempt again.

A one-layer fix is estimated at 1,980 seconds (two dispatches and a call) and a two-layer fix at 3,900. A job whose planning ends inside that window starts a fix it is not expected to finish. The step timeout can then kill it in the middle: no clean stop, and the fix's agent work is lost. `docs/remote-execution.md` promises the opposite: "During the fixes it stops before a fix that does not fit the remaining time".

**Proof.** A probe over `tests/fix_item_drive_run.py`, run as `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/probe_skeptic_fixes.py`. It planted a second round's review and set `HARNESS_JOB_DEADLINE_EPOCH` to 1,500 seconds from the start, which is enough for the planning reviewer (1,140 seconds) and not for a fix (1,980).

- Agents, in order: `user-review-fix-plan-writer`, `architecture-reviewer`, `layer-implementer`, `layer-reviewer`.
- The first fix was started and committed. The drive printed `stopped: budget` only before the second fix.

**Fix.** Drop the exemption for the fix row when fix planning ran in the same drive. A drive that starts at the fixes keeps it, so a chained job still makes progress. No other row changes.

1. `host/run_control.py` → `FileRunSignals.__init__`: add a keyword `first_exempt: bool = True`. In `pause_requested`, compute `first = self._first_exempt and not self._answered_a_stopping_point`. Update the module docstring's sentence on the first stopping point.
2. `host/loop_run.py`: add `planned_in_this_drive: bool = False` to `FixItems`, with its meaning in the docstring. In `run_entry_loop`, pass `first_exempt=request.fix_items is None or not request.fix_items.planned_in_this_drive` to `FileRunSignals`. In the module docstring, qualify "so the first unit of a drive always runs" with this case.
3. `host/engine_run.py`: add `fixes_planned: bool = False` to `EngineRequest`, set by `run_engine` alone as `fix_unfinished` is. In `_drive`, beside `ended.add(phase.flow)`, set it with `replace` when `phase.flow == FIX_PLANNING_PHASE.flow`. `_run_fix_items_row` passes it as `FixItems(unfinished=request.fix_unfinished, planned_in_this_drive=request.fixes_planned)`. State it in step 6 of the module docstring.
4. Tests, under `devscene-flow-host/tests/`:
   - `test_run_control.py`: with `first_exempt=False`, a first stopping point that does not fit answers `True`, and one that fits answers `False`.
   - `test_engine_run.py`: the fix row gets `planned_in_this_drive=True` after a planning row that ran in the same drive, and `False` when planning was already resolved. Update the existing `FixItems(…)` assertions whose drive ran planning first.
   - `test_user_review_fixes_drive.py`: the probe's case. The drive answers `stopped: budget`, no `layer-implementer` runs, the plan is committed, and the next drive starts at the first fix.
   - `test_a_job_out_of_time_goes_on_at_the_next_fix_in_a_fresh_clone` (`test_user_review_fixes_interruptions.py`) must keep passing unchanged.
5. Documentation:
   - `devscene-flow-host/README.md` → **The boundary time check.**: after "A row's first stopping point is exempt from the budget, so a chained job always makes progress", add that the fix row's is not when fix planning ran in the same drive. In the exit-status table, qualify "a row's first set always goes out" the same way.
   - `docs/flow-graph-walker.md` → `### A user-review round's fixes`: add a decision bullet saying the same, with its reason: planning was the job's progress, so the first fix can wait for the next job. In the list under "It also supersedes", name the bullet **PAUSE is checked before the budget, and a row's first stopping point is exempt** as superseded for this case only.

**Deviations from plan:**
- `devscene-flow-host` layer: the `docs/flow-graph-walker.md` edit of step 5 is outside this layer's path and is left to the `general` layer's dispatch.
- No existing `FixItems(…)` assertion's drive ran planning first, so none changed value. The `True` case is a new assertion in `test_a_new_round_replaces_the_ledger_plans_then_fixes_with_no_graph_question`; the `False` case is stated explicitly in `test_a_planned_round_goes_on_to_its_fixes_with_no_planning_agent`.
- `tests/fix_item_drive_run.py` gained `plan_files`, which `plant_round` now uses too, so the new drive case can have its writer write a round's plan.
- `test_a_job_out_of_time_goes_on_at_the_next_fix_in_a_fresh_clone` is unchanged and was not run by this unit, which does not edit its file: deferred to the Run gates phase.
