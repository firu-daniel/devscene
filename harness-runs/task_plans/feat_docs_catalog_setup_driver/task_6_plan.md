### Task 6 — Accept `--engine docs` in the run driver command

**Goal:** Let `devscene-run-driver --engine docs` run a drive and print its hand-off, without adding a file to the branch that today's docs catalog run does not write.

**Depends on:** Task 4, which adds `docs` to `ENGINES`, `PHASE_TABLES` and `SETUP_TABLES`, and already updated the two unknown-engine usage texts in `test_run_driver_command.py` to list `docs`. Task 5, whose `run_engine` hands the `docs` engine off with `next_entry` `"checklist"`, never `NEXT_DONE`, and raises a `RecordError` for a missing checklist.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] In `_drive`, leave the `Observations` object unbound for the `docs` engine. `host/observations.py` states that an unbound object's `start`, `finish` and `put_back` do nothing, so entries stay in memory and no `improvement_observations/<branch>.md` is written or committed. Do not read `CLOSING_LABELS` for this engine, which has no row there.
- [ ] Leave the end-of-run step's condition as it is. It needs `NEXT_DONE`, which this engine never hands off, so no end-of-run check runs.
- [ ] Update the docstring: `docs` as an engine value, `next: checklist` as its hand-off, `[setup-drive] ` as its row's prefix, and that a drive of it binds no observations.
- [ ] Add cases through `main`: a drive over a passed checklist answers `0` with stdout exactly `consumed:\nnext: checklist\n`, writes no observations file and no ledger, and runs no check though `endOfRunChecks` is configured; a missing checklist answers `2` with stdout empty, stderr exactly `run-driver: no docs checklist at <path>` and the same cause in the run log.

**Verification:**

- `devscene-flow-host/tests/test_run_driver_command.py` passes, and its existing case that a task run's observations end with the closing label is unchanged.
