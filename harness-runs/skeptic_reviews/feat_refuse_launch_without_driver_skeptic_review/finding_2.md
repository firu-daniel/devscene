### 2. `docs/watcher.md` says an unreadable main configuration fails the launch, but the run is left as it was

**File:** `docs/watcher.md` (**A launch whose driver cannot start is refused.**) — "| the main checkout's configuration cannot be read |"

The section says that a launch refused for any reason in its table goes to `failed`, with the reason in `launch_refused` and one `failed` notification. Its first row is the main checkout's `devscene.config.json` that cannot be read. No whole pass does that for this cause, because each route to `spawn_engine` meets the same file earlier:

- `resume_parked_run` and `resume_paused_run` log `… the state directory in '<copy>' is unresolvable — leaving it parked` (or `paused`, or `refused`) and return;
- `process_inbox_file` rejects a drop at intake (`hr_inbox_branch_refusal_var`), before any record is written. `reject_preserving_status` moves the file out of the inbox and sends one `failed` notification, which says to repair the file and drop it again;
- a watcher or a job that starts on such a file refuses to start (`cannot resolve '<main>/devscene.config.json' … refusing to start`).

Only a file that breaks between that check and `spawn_engine`'s own read gives the documented reason. Its test reaches the reason by calling `spawn_engine` directly.

**Symptom:** an operator with a broken configuration and a waiting run expects a `failed` record and a notification that never come. The run stays `parked`, `paused` or refused, and one log line per pass is the only sign. The remedy the row gives, repairing the file, still works, and that run then goes on by itself, so this is a Should Fix.

**Proof.** A scratch probe on the watcher test fixture broke `devscene.config.json` after the watcher had started, with a `paused` record and a `RESUME` in its copy, and ran one `tick`. The record stayed `paused` with an empty `launch_refused`, no notification was sent, and the log read `paused run 'feat_x': the state directory in '<copy>' is unresolvable — leaving it paused`. The intake and start-up refusals were read in the code, not run. Task 6's **Deviations from plan** says the same of the resume passes.

**Fix:** in `docs/watcher.md` only. The watcher's behaviour is right as it is.

1. Remove the table row that opens `| the main checkout's configuration cannot be read |`.
2. Directly after the table, add this text:

   ```markdown
   **An unreadable `devscene.config.json` in the main checkout is met earlier.** What you do after repairing the file depends on what met it:

   - **A watcher that was starting** refused to start. Start it again.
   - **A job that was starting** refused to start. Its main checkout is the job's own checkout, so commit the repair on the run's branch, push it, and dispatch the job again with the **Run workflow** form ([`remote-execution.md`](remote-execution.md) → `### Working a run from GitHub alone`).
   - **A drop** was rejected at intake: the file left the inbox, and one `failed` notification says why. Drop it again.
   - **A parked, paused or refused run** was left as it is, with its answer or its `RESUME` in place. Do nothing more: the next pass goes on. No notification is sent for it, and the only sign is one `watcher.log` line per pass, `… the state directory in '<copy>' is unresolvable — leaving it <status>`.

   Only a file that breaks while a launch is being made fails that launch, with the reason `'<main>/devscene.config.json' could not be read: repair that file`.
   ```

Leave item 1 of **When a launch takes it.** as it is: `planning_driver_ready` does ask that question first.
