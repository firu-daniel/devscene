### Task 7 — Let the shared planted round implement its fixes

**Goal:** `round_planning_run.py` can have a round's fixes implemented, reviewed and committed on both routes, and the agreement suite of the planning holds again now that a typed round goes on past the plan.

**Depends on:** Task 6. A typed round ends in `action: done` once `R3` is ticked, its `next:` the first open entry after it.

**What is there.** `round_planning_run.py` plants a round and drives it headless or through a stand-in for the session, `terminal_docs_run.py` → `drive_session`. Its commit wrapper takes artifact commits only, and a `STOP` file ends a headless drive at the `fix-plan` commit. `fix_item_drive_run.py` has a wrapper that takes `--unit review_item` through the real `unit-commit-lib.sh`, without `--leave-out`. `task_planning_run.py` did the same step for a task run, and its helpers can be imported.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_terminal_round_agreement.py`

**Work:**

- [ ] `writes_round_plan`: its findings are `[x]` by default, so both routes tick `R3` with no implementer and the planning suites stay about planning. With an argument they are open, with a severity, one or two layers and a commit type.
- [ ] The wrapper answers `--unit review_item` through the real library: the stage set with `--leave-out`, a NUL-separated list under the state directory that `ucl_stage_set` takes as its eighth argument; the tick; `--findings` and `--prefix`; `--require-work` with exit `5`; the subject and the body record. `kill_at_commit` takes a finding's number, before the tick, between the tick and the commit, and after the commit landed.
- [ ] A headless drive is stopped once `R3` is ticked, not at the plan's commit, so both routes are compared at the same place. `layer-implementer` and `layer-reviewer` are scripted on both routes. An answer can write, change and delete files anywhere in the checkout.
- [ ] On request the restore script has the real one's effect: files outside the state directory go back to `HEAD`, and untracked ones there are removed.
- [ ] A round can be planted with its plan committed and the ledger at `R3`, so a case need not play the planning. `test_terminal_round_agreement.py`: every run ends after `R3`. No other expectation changes.

**Verification:**

- `test_terminal_round_agreement.py` passes with the cases it had. Its diff touches the end of a run alone: the next entry, the ledger marks, the last commit and the plan's ticked entries.
- The module docstring says what a default plan holds and where a drive stops.

**Deviations from plan:**

- `devscene-flow-host/tests/task_planning_run.py` is edited too: its `_RESTORER` is now `RESTORER`, so `round_planning_run.py` imports the restore script instead of copying it.
- **Assumption:** the plan's argument for open findings is `writes_round_plan(fixes=…)`, a sequence of `fix_item_drive_run.py`'s `Fix`. Reversible: a test helper's signature.
- **Assumption:** `RoundPlanningRun(layers=True)` now has the layers `app`, `server` and `general`, so a fix can span two. Reversible: planted configuration.
- No committed case drives a fix here; Tasks 10 to 12 do. The wrapper, the kill points, `plant_planned` and the restore were run by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<file>.py`. Over three findings (each severity, a two-layer one, a failed review, a deleted file, a `prohibited` one) both routes gave equal outcomes, with and without `phases.qa`. `--leave-out` kept an untracked file of the user's out in a run copy and in the main checkout, a fix with no work was redone and then committed with its body record, and a kill at each of the three points on either route was taken over by a headless drive to `R3`, with no fix committed twice.
- The probe showed a limit of the artifact wrapper planted by `fix_plan_drive_run.py`: a file staged before an artifact's commit is committed with it, which the real wrapper does not do. It is listed under the docstring's *"Deliberately not covered"*. Task 12's staged-file cases need it changed.
