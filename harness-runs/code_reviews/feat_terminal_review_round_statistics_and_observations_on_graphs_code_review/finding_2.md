### 2. Reopen a tick a killed session left before a headless run commits it

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_run_start`) — "reopen_uncommitted_tick(worktree, state_dir, branch)", the call under "if request.terminal is None:"
**Class:** Wrong behaviour
**Failure:** If a headless run takes over a round whose session was killed after the commit wrapper ticked `R5o` on disk and before that commit landed, then `R5o` is committed as done and the round's derived observations reach no commit.

**Problem.** `commit-on-branch.sh` ticks the ledger on disk and then commits. A session killed between the two leaves the tick with no commit behind it. A typed `run` takes such a tick back, because it gives `reopen_uncommitted_tick` the entries `_FIXES_AND_LATER_ENTRIES`. A headless drive gives it none, and the default, `_ROUND_ENTRIES` in `host/fix_item_entry.py`, has neither `R5s` nor `R5o`. So the headless start commits the ledger as it is on disk:

- **At `R5o`** `Observations.start` has already dropped the uncommitted block. With the tick at `HEAD` the row does not write it again, and goes on at `commit`. The block is lost.
- **At `R5s`** the tick lands in a ledger commit of its own, before the statistics, which then follow without it.

The task prompt asks that an interrupted round *"passes over no step whose work was not committed"*, and that this *"also holds [...] when a headless run takes over from a session"*. The window is short, but the loss is permanent, and `test_terminal_review_closing_interruptions.py` asserts it today (its `lost`). Task 12 recorded it as *"A defect found and not fixed"*.

Adding both entries to `_ROUND_ENTRIES` would also change what a headless run does after another headless run, which the task prompt excludes. The digest in `ClosingFilesRecord` tells the two apart: only a typed call notes one. Compare that digest with the file's bytes at `HEAD`, never the file on disk with `HEAD`. `_drive` calls `request.observations.start()` before `_run_start`, and that call drops the uncommitted block. When the block was all the session had added, the file on disk is then as `HEAD` has it, although the block is in no commit. That happens when a headless run commits `R5s` and stops, and a session with no notes of interactive tests is then killed at the ticked `R5o`.

Probes over `RoundPlanningRun`, with the helper below patched in memory, showed:

- Without the helper, a headless run that takes over at the ticked `R5o` ends with no block under the round's label.
- With it, a round whose session was killed at the ticked `R5s` or `R5o` ends with the statistics in the commit that ticks `R5s` and one block, in the commit that ticks `R5o`. This holds for the order above too, where a comparison of the file on disk names nothing and loses the block.
- After a session killed right after either commit landed, the digest equals `HEAD`'s and names nothing.
- At the `ledger-flip` rows of both entries it names nothing, and the ledger lands as it is on disk.
- After a headless drive killed at the ticked `R5s` or `R5o`, no digest is held and nothing changes.

**Fix.**

1. In `host/engine_run.py`, in the branch for a round without a `terminal`, call `reopen_uncommitted_tick` a second time, after the one that is there, with the entries of a new helper, and only when it names any:

   ```python
   def _steps_a_session_left(worktree: Path, state_dir: str, branch: str) -> tuple[str, ...]:
       """`R5s` and `R5o`, each while `ClosingFilesRecord` holds a digest of its file that is not
       the SHA-256 of the file's bytes at `HEAD`: a typed call left it and its commit did not land.
       The file on disk is not asked, since `Observations.start` has dropped the block by then."""
       digests = ClosingFilesRecord(worktree, state_dir, branch).read()
       files = {
           REVIEW_STATISTICS_ENTRY: plain_path(statistics_path(state_dir, branch)),
           REVIEW_OBSERVATIONS_ENTRY: observations_path(worktree, state_dir, branch)
           .relative_to(worktree)
           .as_posix(),
       }

       def is_at_head(rel: str) -> bool:
           head = bytes_at_head(worktree, rel)
           return head is not None and hashlib.sha256(head).hexdigest() == digests[rel]

       return tuple(
           entry for entry, rel in files.items() if rel in digests and not is_at_head(rel)
       )
   ```

   `bytes_at_head` and `plain_path` are in `host/users_changes.py`. A file `HEAD` does not hold counts as not landed. Do not use `uncommitted_changes` or `stored_as_committed` here. Leave `_ROUND_ENTRIES` as it is.
2. State the rule in step 3 of the docstring of `host/engine_run.py`, at the item on `reopen_uncommitted_tick`, and in `devscene-flow-host/README.md` at the item that opens *"`reopen_uncommitted_tick` reopens each `R3`, `RU`, `RG`, `R5d`, `R5c` or `R5` tick"*: a headless drive of a round also reopens an uncommitted tick of `R5s` or `R5o` while `ClosingFilesRecord` holds a digest of that step's file that is not the SHA-256 of the file's bytes at `HEAD`.
3. In `docs/cli.md` → **Changing routes.** of a user-review round, the item *"During the statistics and the observations"* ends *"It also commits a tick of `R5s` or `R5o` that you set and did not commit, and does not do that step."* Add after it: *"One case differs: when a session had written that step's file and not committed it, the headless run takes the tick back and does the step again."*

**Tests.**

- In `devscene-flow-host/tests/test_terminal_review_closing_interruptions.py` → `test_a_round_killed_at_a_commit_is_taken_up`, the two rows cut at the `ticked` point and continued by a headless drive now end as the `before` point does: the writer goes out again after `R5s`, and the block is in the commit of `R5o`. Only the lone ticks, the `ledger-flip` rows, still land with the ledger as it is on disk. Remove `lost` from the case and from `_assert_ended`, and the part of the docstring that opens *"What a headless drive does otherwise than a session, asserted as it is today"*, but for what still holds of a lone tick.
- In the same file, add a case for the order where the block is all the session added. Plant the round without `notes_tests`, which `_Variant.plant` always calls today. Drive it headless with `drive_headless(until="R5s")`, kill a session at the ticked `R5o` with `kill_at_commit("observations-R5o", landed=False, ticked=True)`, then drive it headless to `R5o`. It must end with `R5o` ticked at `HEAD`, exactly one block under the round's label at `HEAD`, that block in the commit that ticks `R5o`, and the statistics writer sent out once.
- In `devscene-flow-host/tests/test_engine_run.py`, add the case that a headless round with such a tick and no digest commits the ledger as it is on disk, as before.
