### Task 3 — Drive a round's update from a terminal

**Goal:** `run_engine` with a terminal on the `user_review` engine goes straight from the last fix into the UI-test plan update, and hands off at the first open entry after `RU`.

**Depends on:** Task 2: `run_ui_test_plan_row(request, worked_in_this_drive=…, round_number=<n>)` takes a `RowRequest` with a `terminal`. Its `AgentsNeeded` and `PromptEdited` pass through this engine.

**What stays.**

- The caller gives the engine's whole table, a new round discards every row's older walk, and all graphs are in the digest. The rows after the update do not run here.
- With `phases.qa` off `RU` is `[-]`, so the row is resolved and runs nothing.
- The start already goes by the ledger's round once `R3` is resolved (`fixes_begun`), leaves the whole tree out of the modified-files question, and takes back a tick of `RU` that no commit holds. The update needs each of these as it is.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `UI_TEST_PLAN_PHASE`.
- [ ] `_run_ui_test_plan_row` passes the ledger's round, `_fix_round(…, typed=True)`, with a `terminal`, and none in a headless drive, which keeps the active round.
- [ ] `_hand_to_the_session` checks the input files with `require_screened_fixes` after a pass that ran the fix row or the UI-test plan row, one resumed at the latter included. Today it looks at the fix row alone, so a newer review file dropped while the writer is out would be read as an edit.
- [ ] Update the module docstring where it says that only the rows up to the fix row run, which check comes before the hand-off, whose the fix row's round is, and that what a later step left is the session's once `R3` is resolved: that now holds from `RU` on, and the update's own row tells the user's plan files from the run's.

**Verification:**

- `test_engine_run.py`, headless cases unchanged:
  - From the last fix's review to the writer in one call, and from the writer's return to a hand-off at `R4`. With `R4` `[-]`, at `RG`. With `phases.qa` off, no writer and a hand-off at `RG`. A plan with nothing to fix goes on to the writer in the call that ticks `R3`.
  - Resumed at the update's row with no gate, setup or publish step recorded.
- `RU` resolved, with a source file, a changed UI-test index and a review file of an interactive test left uncommitted: no question, no row run, every byte kept, a hand-off at the first open entry. The same with the walk still saved at the update's commit or its tick.
- A newer review file dropped while the writer is out: the update is committed with the older round's ledger, the drive hands off at that round's next entry, and only the next `run` starts the newer round.
- The task prompt edited while the writer is out: the return is committed, the prompt screened again in the same call, and no second writer goes out. The same edit found before the writer goes out: screened first, then the writer.
- The cases that ended in `next_entry="RU"` now hand the writer out. Each keeps its other expectations.
