### Task 5 — Drive a round's fixes from a terminal

**Goal:** `run_engine` with a terminal on the `user_review` engine goes straight from the committed fix plan into the fixes, and hands off at the first open entry after `R3`.

**Depends on:**

- Task 4: `run_entry_loop` with `terminal` and `FixItems(…, round_number=<n>)`, whose `AgentsNeeded` and `PromptEdited` pass through this engine.
- Task 2:
  - `require_screened_fixes(repo_root, state_dir, branch, number)`, which raises `PromptEdited` for an input file not screened as it is on disk, and lets a newer review file pass;
  - `fixes_begun(repo_root, state_dir, branch, number) -> bool` in `host/fix_item_entry.py`: whether a fix of the round was picked or landed, or `R3` is resolved in `HEAD`;
  - `SetupRequest.fixing_round: int | None = None`. With a number, the setup row's `write_ledger` keeps that round's ledger whatever newer review file is on disk, and asks when the round's own review file is missing.

**What stays.** The caller gives the engine's whole table, every row's older walk is discarded when a new round starts, and all graphs are in the digest. The rows after the fixes do not run here: their steps are the session's.

**Why the start needs the round.** After a `PromptEdited`, `_run_rows` runs `_run_start` again, and `_ledger_is_this_drives` goes by the newest review file on disk. With a newer file waiting it would discard every walk and replace the ledger, and the round's open fixes would never be made.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `FIX_ITEMS_PHASE`. The fix row is bound to the round in the ledger's first line, not to the newest review file, in its runner and in its resolved check, so a newer file that arrives during the fixes does not move a call to another plan. A headless drive keeps the active round.
- [ ] The checks of the input files: `require_screened_round` before the fix row starts in a call that ran the planning row, so a newer review file dropped during the planning still takes the round over; `require_screened_fixes` with the ledger's round before the hand-off of a pass that ran the fix row.
- [ ] The start goes by the ledger's round, not the newest review file, in two cases: after a `PromptEdited` out of the fix row or out of the check before its hand-off, and in a call resumed at the setup row when `fixes_begun` holds for the ledger's round. In both:
  - no walk is discarded, `restart` is unset, and the setup row gets `fixing_round`;
  - after an edit, the graph gate and the taking back of ticks run before the setup row, as for a ledger of the active round; a resumed setup row keeps its order, the gate after it;
  - the check after a resumed setup row is `require_screened_fixes` in place of `require_screened_round`.

  A `run`, a `PromptEdited` out of the planning row or out of the check before the fix row starts, and a resumed setup row of a round with no fix begun go by the newest review file, as today. The screen lists every review file, so a waiting newer one is screened with the edited file, and an unsafe one is asked about as today; neither starts its round.
- [ ] What an earlier step left, with a terminal and `R1` and `R2` resolved:
  - `_left_by_an_earlier_drive` is `(WHOLE_TREE,)` with no fix unfinished, also for a round held as above. While `R3` is open the fix row itself tells the user's files from the run's. Once it is resolved, what an interrupted later step left is neither asked about nor touched.
  - `reopen_uncommitted_tick` is called with `R3` and every entry after it: `R3`, `RU`, `RG`, `R4`, `R5d`, `R5s`, `R5o`, `R5c` and `R5`. The default entries, which a headless drive keeps, lack `R4`, `R5s` and `R5o`, whose ticks the session makes on disk before their commit. The setup row commits the ledger as it is on disk, so a tick left there would land without its artifact and its step would never run. Taking such a tick back on disk is the one change made to what a later step left.
- [ ] Update the module docstring where it says that the walk ends after fix planning, that a started fix is asked about, when the round is checked, which ticks are taken back, and what follows a `PromptEdited`.

**Verification:**

- `test_engine_run.py`: from the last gate's return to the first implementer in one call; resumed at the fix row with no gate, setup or publish step recorded; the last fix's commit, then a hand-off at `RU`, at `RG` with `phases.qa` off; a plan with nothing to fix, handed off in the call that committed it.
- `R3` resolved, with a source file, an untracked file and a review file of a gate round left uncommitted: no question, no row run, every byte kept, hand-off at the first open entry.
- A newer review file dropped while the plan's gate is out starts the newer round; dropped while an implementer is out, the older round's fixes go on to its hand-off, and the next `run` starts the newer one.
- The task prompt edited while an implementer is out, with a newer review file on disk before the next `returned`; and the same edit with the newer file dropped while the re-screen's reviewer is out. In both the ledger's first line and the committed fixes stay, the older round goes on with its open fix once the files are screened, and only the next `run` starts the newer round. The same edit found before the hand-off, with `R3` ticked, hands off at the older round's next entry.
- A newer review file dropped during the screen of a planned round with no fix begun still starts its own round: the case that asserts it keeps its expectations about the newer round.
- `R3` resolved and one later entry ticked on disk, open in `HEAD`, its artifact uncommitted: one case each for `R4`, `R5s` and `R5o`. No commit holds the tick afterwards, `next:` names the entry, and the artifact keeps its bytes.
- A killed headless fix with a changed source file is no longer asked about: the case that asserts the question for a fix is replaced. Those for a test fix and an end-of-run fix, whose round has `R3` resolved, now assert that nothing is asked and nothing changes.
- The headless cases of the file pass unchanged.
