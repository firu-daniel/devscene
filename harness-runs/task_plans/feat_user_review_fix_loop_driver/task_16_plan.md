### Task 16 — Prove that interrupted fixes continue from their commits

**Goal:** Show that no stop, pause, overload, kill or new job loses a committed fix, commits half of one, resets the review limit or parks on the fix's own leftovers.

**Depends on:** Task 15, whose `tests/fix_item_drive_run.py` → `FixItemRun` plants the round, scripts the implementer and the reviewer per drive, and can kill a drive at an agent's session or at a fix's commit. It keeps `FixPlanRun`'s `lose_walk`, `publish_for_real` and `clone_afresh`.

`FixPlanRun`'s restore script is a fake that changes nothing. These cases need the run copy's edits undone, so they need a restore that really does it.

### Targets

- `devscene-flow-host/tests/test_user_review_fixes_interruptions.py` (new)
- `devscene-flow-host/tests/fix_item_drive_run.py`

**Work:**

- [ ] `fix_item_drive_run.py`: an option that plants a restore script returning tracked files outside the state directory to `HEAD` and removing untracked ones there, printing the line `host/drive_start.py` parses.
- [ ] A STOP, a PAUSE, three undelivered runs and a kill, each in the second of two fixes. The next drive starts at that fix and runs it whole, the first fix's commit stays, and no commit holds the text the interrupted agent wrote. The kills fall in the implementer, in the reviewer, and at the commit. An index or a ledger ticked on disk only skips no fix and no step.
- [ ] The limit: four failed reviews, then a kill, leave one more review, with the walk kept and with it lost. A spent limit asks again without starting an agent when its question was removed. After an answer, five new failures are needed. An answer the watcher archived on a stop still reaches its fix and still counts.
- [ ] The working tree: a modified source file parks the round's start when no fix is unfinished, both before the first fix and between two fixes after a pause. After an interrupted fix it does not.
- [ ] A GitHub job: with no time left, the drive stops as `budget` before the next fix with everything pushed, and a fresh clone goes on at that fix. An unfinished fix's review files, copied into the clone as the state bundle does, still count.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fixes_interruptions.py` passes.
- Drives are cut at a session or a commit, never after a length of time.
