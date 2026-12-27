### Task 3 — Drive a round's update from a terminal

**Goal:** `run_engine` with a terminal on the `user_review` engine goes straight from the last fix into the UI-test plan update, and hands off at the first open entry after `RU`.

**Depends on:** Task 2: `run_ui_test_plan_row(request, worked_in_this_drive=…, round_number=<n>)` takes a `RowRequest` with a `terminal`. Its `AgentsNeeded` and `PromptEdited` pass through this engine.

**What stays.**

- The caller gives the engine's whole table, a new round discards every row's older walk, and all graphs are in the digest. The rows after the update do not run here.
- With `phases.qa` off `RU` is `[-]`, so the row is resolved and runs nothing.
- The start already goes by the ledger's round once `R3` is resolved (`fixes_begun`), leaves the whole tree out of the modified-files question, and takes back a tick of `RU` that no commit holds. The update needs each of these as it is.
- A headless drive goes by the active round, a newer review file included.

**What is missing.** `_run_start` goes by the ledger's round (`fixing`) only in a call that resumes the setup row or after an edited input. The `run` that follows an answered question is neither. With a newer review file there, it would discard the older round's walks and write the newer round's ledger, and the older round's committed fixes would never get their update.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `UI_TEST_PLAN_PHASE`.
- [ ] `_run_ui_test_plan_row` passes the ledger's round, `_fix_round(…, typed=True)`, with a `terminal`, and none in a headless drive, which keeps the active round.
- [ ] In `_run_start`, `fixing` also holds in a fresh `run` with a `terminal` while the update of the ledger's round is under way. The start then does what it does after an edited input: it keeps the walks, runs the gate, leaves `restart` unset and hands the setup row that round as `fixing_round`. An update is under way when `HEAD`'s ledger has `R3` resolved and `RU` open and one of these is there for that round:
  - an open question or an answered pair of it, archived ones included (`records/ui_test_plan_parks.py` → `read_open_update_parks`, `read_update_pairs`);
  - its started-update record, or one that cannot be decoded (`host/open_ui_test_update.py` → `unfinished_update_paths`);
  - a saved walk of the update's graph (`host/store.py` → `saved_walk_stamp`), the only sign left when a call was killed at the lone tick.
- [ ] `_hand_to_the_session` checks the input files with `require_screened_fixes` after a pass that ran the fix row or the UI-test plan row, one resumed at the latter included. Today it looks at the fix row alone, so a newer review file dropped while the writer is out would be read as an edit.
- [ ] Update the module docstring where it says that only the rows up to the fix row run, which check comes before the hand-off, whose the fix row's round is, when the start goes by the ledger's round, and that what a later step left is the session's once `R3` is resolved: that now holds from `RU` on, and the update's own row tells the user's plan files from the run's.

**Verification:**

- `test_engine_run.py`, headless cases unchanged:
  - From the last fix's review to the writer in one call, and from the writer's return to a hand-off at `R4`. With `R4` `[-]`, at `RG`. With `phases.qa` off, no writer and a hand-off at `RG`. A plan with nothing to fix goes on to the writer in the call that ticks `R3`.
  - Resumed at the update's row with no gate, setup or publish step recorded.
- `RU` resolved, with a source file, a changed UI-test index and a review file of an interactive test left uncommitted: no question, no row run, every byte kept, a hand-off at the first open entry. The same with the walk still saved at the update's commit or its tick.
- A newer review file dropped while the writer is out: the update is committed with the older round's ledger, the drive hands off at that round's next entry, and only the next `run` starts the newer round.
- A newer review file dropped while the update is under way, then a fresh `run`, once for each sign: a question answered, one still open (it is asked again), a started-update record alone, and a walk saved at the tick with no record. The ledger stays the older round's, its walk is kept, and its update goes on up to `RU`. The `run` after that starts the newer round. The same file with `R3` resolved and no sign, or with `RU` resolved, starts the newer round at once. A headless drive with an answered question starts the newer round, as before.
- The task prompt edited while the writer is out: the return is committed, the prompt screened again in the same call, and no second writer goes out. The same edit found before the writer goes out: screened first, then the writer.
- The cases that ended in `next_entry="RU"` now hand the writer out. Each keeps its other expectations.
