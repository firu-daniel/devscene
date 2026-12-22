### Task 17 — Name the run driver among the writers of a round's section in the run-report package

**Goal:** Make the two docstrings that say who calls and commits the run summary true for a round the run driver finishes.

**Depends on:** Task 8, whose driver step runs `run-summary.sh write-round <branch>` for a round and commits the file through `--artifact run-summary` with `R5` ticked.

**What must not change.** Any code, the section's text and the package README, which names no caller. `put-back` stays the engine session's: the driver puts the file back itself.

### Targets

- `devscene-run-report/src/devscene_run_report/commands/run_summary.py`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`

**Work:**

- [ ] **`commands/run_summary.py`.** The docstring's first sentence says that an engine session or the run driver calls the command. Under *"Deliberately not covered"*, the driver's completion step commits the summary with the `D` tick on a task run and with the `R5` tick on a round.
- [ ] **`render/run_summary.py`.** Under *"Deliberately not covered"*, the file is committed by the engine session or by the run driver.

**Verification:**

- `git diff` on both files changes docstring lines alone.
- `bash scripts/python-service.sh --package devscene-run-report lint` passes.
