### Task 17 — Document the driven fixes in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` describe the round's fix row and the new place where the engine session takes over.

**Depends on:** Tasks 5 to 14, which built what this text describes. Read their code, not this summary, for each fact:

- The row walks `user_review_fixes`, owns `R3` and narrates `[fixes-drive] ` (`host/phases.py` → `FIX_ITEMS_PHASE`).
- Each layer of a fix is implemented and reviewed, then the fix is one commit. A Should Fix's type is read from its finding file.
- The limit of five failed reviews per layer is counted from the review files `HEAD` does not hold, above the number the last answered limit question names.
- An interrupted fix is undone and run again whole. Without one, a modified tracked file parks the round, and untracked files are left alone.
- An answer is matched by fix and round. On a new round the hand-off is at `RU`, or at the first entry after it that is open.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it is`: add the fix row to the list of loop rows.
- [ ] After the passage on a round's fix planning, add one on the round's fixes, with the facts above and the modules that own them. Say that a checkout that is not a run copy keeps an interrupted fix's source edits, because the restore script changes nothing there.
- [ ] Correct every statement the row makes false: that the engine has one row, that the drive hands off at `R3`, that everything from implementing the findings on is the engine session's, and what the tree check leaves out.
- [ ] Add the two agreement checks, the new graph and the new records to the places that list them.

**Verification:**

- `grep -nw "R3" devscene-flow-host/README.md` shows no line that still hands the round off there.
- Every module and name the new text cites exists under `devscene-flow-host/src`.
