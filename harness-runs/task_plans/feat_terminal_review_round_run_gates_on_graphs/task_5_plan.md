### Task 5 — Drive a round's gates after the interactive tests

**Goal:** `run_engine` with a terminal on the `user_review` engine hands over at `R4` while it is open, takes the gates once it is resolved, and hands over again at the first open entry after `RG`. The ledger's round stays at work until its gates have passed.

**Depends on:** Task 4: `run_review_gates_row(request, worked_in_this_drive=…, round_number=<n>, call_ends=…)`. Its `AgentsNeeded`, `WaitNeeded` and `PromptEdited` pass through this engine.

**What is there.**

- The ledger's order is `R0`, `R1`, `R2`, `R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o`, `R5c`, `R5`. `_unowned_open_entry` already finds an open `R4` before the gates row, and `_hand_to_the_session` hands over there without a fault.
- `_run_start` goes by the ledger's round (`fixing`) in a fresh `run` only while the UI-test plan update is under way (`_update_under_way`). Otherwise a newer review file starts its own round at once.
- `reopen_uncommitted_tick` already takes back a tick of `R4`, `RG` or a later entry that no commit holds.
- `_reopen_loop_ticks` takes back uncommitted ticks in a task run's test fix plans. It leaves a round's alone.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `REVIEW_RUN_GATES_PHASE`. `_run_review_gates_row` passes the ledger's round, `_fix_round(…, typed=True)`, and `call_ends` with a `terminal`, and neither in a headless drive.
- [ ] `fixing` also holds in a fresh `run` with a `terminal` while the round's gates are still to pass: `HEAD`'s ledger has `R3` and `RU` resolved and `RG` open. No other sign is needed, because the prompt asks that a file dropped during the interactive tests changes nothing. With `R3` open the rules of today stay. Once `RG` is resolved in `HEAD`, the next fresh `run` starts a newer round, as today.
- [ ] While `RG` is open, a typed start takes back, through `reopen_index_ticks`, each tick that no commit holds in the test fix plans of `review_gate_key(<the ledger's round>)`, before the graph-change gate. Otherwise a tick left by a kill would start the next gate round without its fix. A headless drive finds this out through `unfinished_gate_fix` and stays as it is.
- [ ] The check before a hand-over is `require_screened_fixes` with the ledger's round after a pass that ran the fix row, the UI-test plan row or the gates row, on both paths that hand over. Today the path for an unowned open entry uses `require_screened_round`, which a newer review file would fail.
- [ ] Update the module docstring and `EngineRequest`'s: which rows run, the two hand-overs, when the start goes by the ledger's round, which check comes before a hand-over, whose the gates row's round is, and that what a later step left is the session's from `RG` on.

**Verification:**

- `test_engine_run.py`, headless cases unchanged:
  - From the update's commit to a hand-over at `R4`. With `R4` `[x]`, and with it `[-]`, on to the gates and to a hand-over at `R5d`, or at `R5s` with `R5d` `[-]`. With `phases.qa` off, from the last fix straight to the gates.
  - An open `R4` starts no gate round, also when `RG` has a saved walk.
  - A running round passes as `WaitNeeded`, and the next call goes straight to the gates row, with no gate, setup or publish step recorded.
- A newer review file dropped while `R4` is open, while a gate round runs and while a gate question is open, then a fresh `run`: the ledger stays the older round's and its gates go on. After `RG` is committed the next `run` starts the newer round. A headless drive starts the newer round at once, as before.
- `RG` resolved, with a source file, a statistics file and a document of a later step left uncommitted: no question, no row run, every byte kept, a hand-over at the first open entry.
- An uncommitted tick of the last test fix is taken back and the fix is made again. One in another round's plan or in the task run's is not touched.
- The cases that ended in `next_entry="RG"` now run the gates row. Each keeps its other expectations.

**Deviations from plan:**

- Evidence downgrade: "the fix is made again" is not executed. `test_engine_run.py` replaces the round Run gates row with a fake, so its case shows only that the uncommitted tick is open again when the graph-change gate runs and stays open to the end of the drive. That the row then makes an open finding's fix rests on Task 4's row suite, which this task did not run.
- The other terminal suites that end at `next: RG` (`test_terminal_review_round.py`, `test_terminal_round_starts.py` and those Task 7 lists) were neither changed nor run here; Tasks 6, 7 and 8 own them, and they are expected to fail until then.
