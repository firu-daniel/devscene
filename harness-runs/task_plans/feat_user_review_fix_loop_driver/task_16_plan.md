### Task 16 — Prove that interrupted fixes continue from their commits

**Goal:** Show that no stop, pause, overload, kill or new job loses a committed fix, commits half of one, resets the review limit or parks on the fix's own leftovers.

**Depends on:** Task 15, whose `tests/fix_item_drive_run.py` → `FixItemRun` plants the round, scripts the implementer and the reviewer per drive, and can kill a drive at an agent's session or at a fix's commit. It keeps `FixPlanRun`'s `lose_walk`, `publish_for_real` and `clone_afresh`, and the option Task 14 added that makes the wrapper refuse the first commit of a named artifact kind. `lose_walk` removes the whole `.flow_walker_state` folder, so the record of the started fix (`open_fix/`) goes with the walk.

`FixPlanRun`'s restore script is a fake that changes nothing. These cases need the run copy's edits undone, so they need a restore that really does it.

### Targets

- `devscene-flow-host/tests/test_user_review_fixes_interruptions.py` (new)
- `devscene-flow-host/tests/fix_item_drive_run.py`

**Work:**

- [ ] `fix_item_drive_run.py`: an option that plants a restore script returning tracked files outside the state directory to `HEAD` and removing untracked ones there, printing the line `host/drive_start.py` parses.
- [ ] A STOP, a PAUSE, three undelivered runs and a kill, each in the second of two fixes. The next drive starts at that fix and runs it whole, the first fix's commit stays, and no commit holds the text the interrupted agent wrote. The kills fall in the implementer, in the reviewer, and at the commit. An index ticked on disk only skips no fix. A ledger ticked on disk only skips no step, on both routes that leave one after the round's last fix: a kill between the `R3` tick and its commit, and a refused `R3` commit whose park at `close` is answered. Each ends with `R3` in its own `chore: Flow progress R3 for feat_x` commit, and no earlier commit carries the tick.
- [ ] The limit: four failed reviews, then a kill, leave one more review, with the walk kept and with it lost. A spent limit asks again without starting an agent when its question was removed. After an answer, five new failures are needed. An answer the watcher archived on a stop still reaches its fix and still counts.
- [ ] The working tree: a modified source file parks the round's start when no fix is unfinished, both before the first fix and between two fixes after a pause. After an interrupted fix it does not, in these two cases as well: a fix whose implementer changed only its finding file, so its commit answers `no_work`, with a PAUSE stopping the loop at `pick`; and a first fix killed in its first implementer, whose walk a graph-change `continue` then discards. Each next drive undoes the leftover edit and runs that fix whole.
- [ ] A GitHub job: with no time left, the drive stops as `budget` before the next fix with everything pushed, and a fresh clone goes on at that fix. An unfinished fix's review files, copied into the clone as the state bundle does, still count.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fixes_interruptions.py` passes.
- Drives are cut at a session or a commit, never after a length of time.
