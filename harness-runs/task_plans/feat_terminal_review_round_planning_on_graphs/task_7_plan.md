### Task 7 — Drive a round's start and fix planning from a terminal

**Goal:** `run_engine` takes a terminal on the `user_review` engine: it runs the setup row and the fix-planning row, goes on in the row that waits for an agent, and hands off at the round's first open step.

**Depends on:**

- Task 4: `require_screened_round(…)` and `PromptEdited`.
- Task 6: `run_fix_planning_row` with `RowRequest.terminal` set, whose `AgentsNeeded` and `PromptEdited` pass through this engine.

**Where this task stops.** The caller, Task 9, gives the engine's whole table and all its graphs, as for a task run. The rows after fix planning are not run here: their steps are the session's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] A terminal is accepted on all three engines, and `TERMINAL_ENGINE` goes. On `user_review` the table stops after `FIX_PLANNING_PHASE`: with that row resolved the drive hands off, `next_entry` being the ledger's first open entry and `None` with none open. The table itself stays whole, because a new round discards every row's older saved walk, and a headless run that takes over must not find one.
- [ ] A drive that resumes the setup row discards no walk, sets no `restart` and runs the graph-change gate after it. A drive that resumes the fix-planning row goes straight to the table. Any other takes the start in today's order.
- [ ] The paths an interrupted drive may have left, with a terminal: a started fix, test fix or end-of-run fix no longer opens the whole tree, because the session cannot take over a headless fixer's edits, so the tree check asks about them. With no saved fix-planning walk the paths are `()`. A resumed setup row reads them again when the ledger is the active round's. The other answers stay.
- [ ] `PromptEdited` out of the row, or out of `require_screened_round` before the hand-off of a pass that ran the row, is narrated as `a review file or the task prompt changed since it was screened; it is screened again before the run goes on`. The drive then calls `abandon` and `abandon_sessions` and takes the whole start again, not the setup row alone: a newer review file needs the older walks discarded and the round's ledger written.
- [ ] `_hand_to_the_session` asks the check of its engine. Reports are committed by `commit_run_reports` on this engine too when a terminal is set. Update the module docstring, and leave a headless drive as it is.

**Verification:**

- `test_engine_run.py`: a fresh round stopping at the screen's reviewer; resumed through setup into the writer; resumed at the fix-planning row, with no gate, setup or publish call recorded; `R2` ticked in this call, then a hand-off at `R3`; `R1` and `R2` resolved with `RG` as the first open entry; nothing open.
- A new round over a finished task ledger, and over an older round's ledger with saved walks of every row: none of those walks is left once the setup row has run, and the walk the new round saves survives a resumed setup row.
- A killed headless fix with a changed source file: the tree check asks, and the file keeps its bytes.
- A newer review file dropped while the older round's writer is out: the new round's ledger, screen and writer, in the same call as far as no agent is needed.
- The headless cases of the file pass unchanged. The one that asserts the refusal of this engine is replaced.

**Deviations from plan:**

- `require_screened_round` is also asked after a resumed setup row, before the gate. With `R2` already ticked the fix-planning row does not run, so a newer review file dropped while the screen's reviewer was out would otherwise be passed over and the drive would hand off at the older round's `R3`.
- **Assumption:** a fix-planning walk that is on disk but cannot be read is a saved walk, so its paths stay open to the row, as `host/run_files.py` → `read_start` treats it. Reversible: one condition in `_left_by_an_earlier_drive`.
- **Assumption:** with a started fix or test fix, the reading goes on to the answers that stay, so an open `RG` still gives its gate round's paths, as it does for a round with no fix started. Reversible: one early return in the same function.
