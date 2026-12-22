### Task 12 — Run the end-of-run checks after a round the driver finished, and never park on their unfinished fix

**Goal:** Make a drive that ends a user-review round run the configured end-of-run checks as a task run's drive does, and make the round's working tree check leave alone what an unfinished end-of-run step left uncommitted.

**Depends on:** Task 11, after which a round's drive hands off `NEXT_DONE` when it ticked `R5`, and edits the same source and test files.

**How the step works today.** `commands/run_driver.py` calls `run_end_of_run_step` last, after the drive-end commits, when the `task` engine handed off `NEXT_DONE`. The step takes the check list, the scripts and the wrapper from the main checkout, commits its fixes once, parks on a check it cannot make pass, and runs again after any answer. Before its first fix it writes a record of the uncommitted tree (`host/end_of_run_record.py`), keeps it while anything is owed, rewrites it when it parks, and clears it once every check passes; every change since the record is committed by the next step.

**Why the tree check must change.** A task run has no working tree check. A round's setup row checks the tree on every launch, before any row, so a killed fix, or an edit a person made to answer the step's question, would park the relaunch before the step could commit it.

**The rule.** While `HEAD`'s ledger has `R5` resolved and the branch's end-of-run record exists, every path is left out. The record is the exact sign: it exists only while a fix or an answer to one is owed a commit. A park with no record (a script that could not be run before any fix started) is answered in the main checkout, so an edit in the run copy at that point still parks: the step would not commit it. **Accepted cost:** while the record exists, any other uncommitted edit cannot be told from the step's own. A record a task run or an older round left does not count while `R5` is open.

**What must not change.** `host/end_of_run_step.py` and a task run's behaviour. A round whose drive hands off at an entry runs no check, since an engine session finishes it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/test_end_of_run_record.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] **`run_driver.py`.** `_drive` runs the step whenever the outcome is `handed_off` with `NEXT_DONE`, on either engine; the `TASK_ENGINE` test and its import go. The docstring says so, and that a hand-off at an entry runs no check.
- [ ] **`end_of_run_record.py`.** Add `unfinished_end_of_run(repo_root: Path, state_dir: str, branch: str) -> bool`: true when `read_committed_ledger_entries` gives `ROUND_COMPLETE_ENTRY` a resolved mark and `EndOfRunRecord(…).read()` is not `None`, an undecodable record counting as one. The docstring states the rule and the accepted cost above.
- [ ] **`engine_run.py` and `setup_functions.py`.** `_left_by_an_earlier_drive` returns `unfinished_summary_paths(…)` where that names any, and otherwise `((WHOLE_TREE,), False)` when `unfinished_end_of_run` holds: never a fix unfinished, since nothing of a fix row is owed. The module docstring's step 3 gains it as its last item. In `setup_functions.py` only the docstring's last bullet changes, naming it.
- [ ] **Tests of the parts.** `test_end_of_run_record.py`: true with `R5` `[x]` in `HEAD` and a record, an undecodable one included; false with no record, with `R5` open in `HEAD` though ticked on disk, and with no committed ledger. `test_engine_run.py`: the setup row is handed `(".",)` and no fix is unfinished in the true case; a modified tracked file does not park the setup row then, and parks it with the record gone.
- [ ] **`test_run_driver_command.py`.** The case *"a finished round hands off done with no end of run check and no closing label"* now expects the check to have run: its script ran, the log gains `[checks-drive] c: running the check bin/check.sh` after the hand-off line, the answer stays `next: done`, and there is still no closing label. A second case: the same round with no check configured logs no `[checks-drive] ` line. The header says so.

**Verification:**

- `tests/test_end_of_run_record.py`, `tests/test_engine_run.py` and `tests/test_run_driver_command.py` each pass on their own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "TASK_ENGINE" -- devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` prints nothing.
