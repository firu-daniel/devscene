### 2. `docs/watcher.md` says every uncommitted edit is committed with the end-of-run fixes, but a workflow edit is discarded

**File:** `docs/watcher.md` (**The sequence for a user-review round.**, steps 9 and 1) — "After an interrupted end-of-run step the next launch parks on no modified file, so an uncommitted edit of your own at that point is committed with the fixes."

The sentence is wrong in three cases, all read from the code and not executed:

- **A file under the root's `.github/workflows/`** is put back to what `HEAD` holds at the start of the next step, so the reader's edit is lost (`devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` → `_put_workflows_back`).
- **A file under a git filter driver** is never committed by a run, because the commit wrapper refuses it (the same module's docstring, *"only a person commits one"*).
- **A step stopped before its first fix** has no end-of-run record, so the next launch does park on a modified file (`devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py` → `unfinished_end_of_run`).

`docs/config.md` already states the first two limits correctly, in its paragraph opening *"On a user-review round, what to do before answering depends on the park."*, so the two documents disagree. Step 1 of the same list has the third inaccuracy in short form: *"every file while an end-of-run step is unfinished (step 9)"*.

**Fix:** in `docs/watcher.md`, two replacements.

1. In step 9, replace

   > After an interrupted end-of-run step the next launch parks on no modified file, so an uncommitted edit of your own at that point is committed with the fixes.

   with

   > While an end-of-run fix, or your correction after a check that still failed, is not committed yet, the next launch parks on no modified file, and an uncommitted edit of your own at that point is committed with the fixes. Two kinds of file are the exception: an edit under the repository root's `.github/workflows/` is put back to what the branch holds, so commit and push it by hand, and a file under a git filter driver is left for you to commit. At any other point after `R5` is ticked, a modified tracked file parks the launch (step 1).

2. In step 1, replace

   > every file while an end-of-run step is unfinished (step 9)

   with

   > every file while an end-of-run fix is not committed yet (step 9)

**Verification:** `git grep -n -e "After an interrupted end-of-run step" -e "end-of-run step is unfinished" -- docs/watcher.md` prints nothing.
