### Task 3 — Undo an interrupted task and keep a copy

**Goal:** Give the flow host the three repairs a typed run makes before it does an interrupted task again: put the task's files back to the last commit while keeping a copy, reopen a tick in the story index that no commit holds, and reopen the ledger entry `A` in the same case.

**Why a copy.** The run cannot tell an edit the user made after the session ended from what the interrupted agent left. With a copy, such an edit is not lost.

**Where this task stops.** It decides nothing: the caller names the paths. Task 6 calls the first two at the `pick` node, Task 7 the third at the start of a drive.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/set_aside.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/tests/test_set_aside.py` (new)
- `devscene-flow-host/tests/test_fix_item_entry.py`

**Work:**

- [ ] `set_aside(repo_root, state_dir, branch, rels) -> str | None`: copy every named file that is on disk to `<stateDir>/scratch/set-aside-<folded branch>/<token>/<rel>`, with its mode and a symbolic link as a link; then return each path to what `HEAD` holds, its type and mode included, or remove it when `HEAD` holds none. All copies are made before the first path is changed. It returns the repo-relative folder, `None` when nothing was copied. The folded branch is `host/screen_calls.py` → `branch_fold`'s, and git ignores the scratch directory.
- [ ] It touches no path it was not given, never follows a symbolic link above a path, removes one file at a time and leaves emptied folders. A path of `filtered_paths` is refused before anything is copied, with a `ValueError` naming it, since its committed form cannot be written without running a filter.
- [ ] `reopen_index_ticks(repo_root, index) -> bool`: when the index on disk differs from `HEAD`'s only in readiness entries that are `[x]` on disk and `[ ]` in `HEAD`, write `HEAD`'s bytes back. Any other difference changes nothing and answers `False`. A commit killed between its tick and its commit leaves such an index.
- [ ] `fix_item_entry.py`: `reopen_uncommitted_tick` takes the entries to judge as an argument whose default is today's six, and accepts `IMPLEMENTATION_ENTRY`. Its behaviour for a user-review round does not change.

**Verification:**

- `test_set_aside.py`: a modified, a deleted, a new, an executable and a symbolic-link file, each copied and put back; a file reached through a linked folder is left alone; a filtered path refuses the whole call with the tree unchanged; two calls never share a folder.
- The index cases: one tick, two ticks, a tick beside another edit, no `HEAD` version.
- `test_fix_item_entry.py`: `A` ticked on disk and open in `HEAD` is reopened when it is asked for, and left alone by the default call.

**Deviations from plan:**

- `set_aside` removes an empty folder in one case: it stands where `HEAD` holds a file or a link, which could not be written otherwise. Every other emptied folder stays.
- **Assumption:** a folder in a file's place that still holds a file the caller did not name makes `set_aside` raise an `OSError`, after the copies and possibly after some paths were put back. The unnamed file stays. Reversible: one check before the copies.
- For Task 6: `set_aside` leaves git's staging area alone, so a new file that was staged is removed from disk and stays staged.
