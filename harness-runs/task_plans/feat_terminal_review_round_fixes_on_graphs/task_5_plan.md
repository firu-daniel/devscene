### Task 5 — Drive a round's fixes from a terminal

**Goal:** `run_engine` with a terminal on the `user_review` engine goes straight from the committed fix plan into the fixes, and hands off at the first open entry after `R3`.

**Depends on:**

- Task 4: `run_entry_loop` with `terminal` and `FixItems(…, round_number=<n>)`, whose `AgentsNeeded` and `PromptEdited` pass through this engine.
- Task 2: `require_screened_fixes(repo_root, state_dir, branch, number)`, which lets a newer review file pass.

**What stays.** The caller gives the engine's whole table, every row's older walk is discarded when a new round starts, and all graphs are in the digest. The rows after the fixes do not run here: their steps are the session's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `FIX_ITEMS_PHASE`. The fix row is bound to the round in the ledger's first line, not to the newest review file, in its runner and in its resolved check, so a newer file that arrives during the fixes does not move a call to another plan. A headless drive keeps the active round.
- [ ] The checks of the input files: `require_screened_round` before the fix row starts in a call that ran the planning row, so a newer review file dropped during the planning still takes the round over; `require_screened_fixes` with the ledger's round before the hand-off of a pass that ran the fix row. `PromptEdited` out of that row is handled as one out of the planning row is.
- [ ] `_left_by_an_earlier_drive` with a terminal and `R1` and `R2` resolved is `(WHOLE_TREE,)` with no fix unfinished. While `R3` is open the fix row itself tells the user's files from the run's. Once it is resolved, what an interrupted later step left is neither asked about nor touched.
- [ ] `reopen_uncommitted_tick` runs as today, so an `R3` ticked on disk alone is ticked again in its own commit. **Assumption:** a later entry's tick that no commit holds is taken back too, as today, because its artifact may be uncommitted. Reversible: one argument.
- [ ] Update the module docstring where it says that the walk ends after fix planning, that a started fix is asked about, and when the round is checked.

**Verification:**

- `test_engine_run.py`: from the last gate's return to the first implementer in one call; resumed at the fix row with no gate, setup or publish step recorded; the last fix's commit, then a hand-off at `RU`, at `RG` with `phases.qa` off; a plan with nothing to fix, handed off in the call that committed it.
- `R3` resolved, with a source file, an untracked file and a review file of a gate round left uncommitted: no question, no row run, every byte kept, hand-off at the first open entry.
- A newer review file dropped while the plan's gate is out starts the newer round; dropped while an implementer is out, the older round's fixes go on to its hand-off, and the next `run` starts the newer one.
- A killed headless fix with a changed source file is no longer asked about: the case that asserts the question for a fix is replaced. Those for a test fix and an end-of-run fix, whose round has `R3` resolved, now assert that nothing is asked and nothing changes.
- The headless cases of the file pass unchanged.
