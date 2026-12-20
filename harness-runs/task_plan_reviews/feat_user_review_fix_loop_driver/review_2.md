# Task plan review — round 2

verdict: FAIL
review_mode: converging

The three Must Fix items of round 1 are resolved in the planned behaviour. The finding below is about the tests added for the first of them.

## Must Fix
1. **`task_14_plan.md` — the two new interruption cases cut the drive at the screen's `R0` commit, never at the `R3` commit**
   Task 14 selects the commit to kill or refuse by artifact kind alone, "the first commit of a named artifact kind". The `R3` tick is not the first `ledger-flip` call of any drive. The setup row runs on every launch, and `cli/templates/scripts/flows/user_review_setup.graph.json` always passes through `commit_marked`, whose `commit_screened` function calls the wrapper with `--artifact ledger-flip --entry R0` (`host/screen_functions.py` → `_commit_screened`). That call is made in a later launch too, where it only ends in exit 3. The fixture's kill check in `tests/fix_plan_drive_run.py` → `_WRAPPER` compares the kind when the wrapper is called, before anything is staged, and the new refusal is specified the same way. So a first drive, or any drive after it, is cut at `R0`:
   - Killed there, `R3` is still `[ ]` on disk. The next drive plans the round, makes the `R3` commit and hands off at `RG`. Every assertion the bullet states holds, with or without `reopen_uncommitted_tick`.
   - Refused there, the setup walk parks at its own `commit_screened` or `commit_marked` node, so the drive never "parks at `close`".

   `task_16_plan.md` takes the same option from Task 14, for "a kill between the `R3` tick and its commit, and a refused `R3` commit", and has the same problem.
   **Raised against:** "gets an option that makes the wrapper refuse the first commit of a named artifact kind with exit 1, before anything is staged" and "a drive killed at its `ledger-flip` commit"
   **Must hold:** the fixture can kill a drive at, and refuse, the `ledger-flip` commit of the entry `R3` itself, and each of the two cases shows that `R3` was `[x]` on disk and `[ ]` in `HEAD` before the next drive starts.
   **Class:** Wrong build
   **Failure:** If the implementer kills a drive at its first `ledger-flip` commit as Task 14 states, then the kill lands on the `R0` commit, `R3` is never ticked on disk, and the case passes even when `reopen_uncommitted_tick` is not called; the refused case parks in the setup graph and cannot reach `close`.
   **Fix:** In `task_14_plan.md`, let the kill and the refusal in `fix_plan_drive_run.py` name the entry as well as the kind, for example `ledger-flip R3` matched against the call's `--entry`, with a kind alone still working for the existing cases. Have both new cases assert, before the next drive, that the ledger on disk has `R3` ticked and `run.marks("HEAD")` has it open. In `task_16_plan.md`, restate the option in its `**Depends on:**` line as Task 14 then defines it, for the kill and for the refusal.

## Should Fix
1. **`task_10_plan.md` — the two committed readers have target suites but no stated cases.** `test_ledger.py` and `test_readiness.py` are targets, and no test bullet says what they gain. State, for `read_committed_ledger_entries` and `read_committed_readiness`: the entries `HEAD` holds while the disk differs, `()` when `HEAD` holds no file, and the whole `RecordError` message for text that is not UTF-8 and for an index with no readiness heading.
