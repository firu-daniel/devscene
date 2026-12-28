# Review plan meta-review — iteration 0

## Must Fix
1. **The helper of Finding 2 misses `R5o` when the session noticed nothing of its own, so the block is still lost** — refers to review finding #2. File: `finding_2.md`.
   Fix step 1 reopens an entry *"while `ClosingFilesRecord` holds a digest of its file and the file differs from `HEAD`"*, and has the difference read from the disk with `uncommitted_changes` and `stored_as_committed`. The helper runs in `host/engine_run.py` → `_run_start`. `_drive` calls `request.observations.start()` before that, and a headless `start` has by then dropped the uncommitted block and rewritten the file, as the finding itself says (*"`Observations.start` has already dropped the uncommitted block"*). When the block was all the session had added, the file is then as `HEAD` has it, the helper names nothing, and the tick is committed without the block.

   This order is reachable: a headless run commits `R5s` and stops, a session goes on and is killed at the ticked `R5o` with no notes of interactive tests, and a headless run takes over again. The finding's own probe and its test rows do not show it, because there the session also ran the statistics writer, whose session entry keeps the file different from `HEAD`.

   Probe over `RoundPlanningRun`, with the finding's helper patched in memory, run as `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_finding_2.py`:
   - the session ran the statistics too: `R5o` is reopened, and `HEAD` ends with one block under the round's label;
   - a headless run did `R5s`, and the session only `R5o`: the digest is held, the file does not differ from `HEAD`, nothing is reopened, and `HEAD` ends with `R5o` ticked and no block.

   A second probe replaced the condition with *the held digest is not the SHA-256 of the file's bytes at `HEAD`*. Both orders then ended with the block at `HEAD`.
   **Class:** Wrong build
   **Failure:** If the implementer builds `_steps_a_session_left` as Fix step 1 of `finding_2.md` states, then a headless run that takes over from a session killed at the ticked `R5o`, after a headless run committed `R5s` and with no session notes, commits `R5o` as done with the round's block in no commit.
   **Fix:** in `finding_2.md`:
   - change the condition in Fix step 1, in the helper's docstring and in the sentence on how to read the difference, so that it does not depend on the file on disk after `Observations.start`. The probed form: an entry is named while a digest of its file is held and that digest is not the SHA-256 of the file's bytes at `HEAD` (`host/users_changes.py` → `bytes_at_head`). A digest left by a commit that landed equals `HEAD`'s and names nothing;
   - make the rule in Fix step 2 say the same;
   - add to **Tests** the case above: a headless drive to the commit of `R5s`, no session notes, a session killed at the ticked `R5o`, then a headless drive. It must end with one block under the round's label at `HEAD`.
