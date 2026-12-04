### Task 7 — Stop launching the setup session: the watcher runs the driver first

**Goal:** With the ledger written by the driver's setup graph, a ready script-driven launch is now two steps: `devscene-run-driver`, then, on its hand-off, the engine session. The watcher stops launching the setup session and its `PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH` clause. In job mode it passes the remote-job exclusion that session used to record, so the exclusion is honoured in every execution mode (`harness-runs/lessons.md` → `## Unattended control loops`, *"A recovery … covers every execution mode"*).

**Depends on:**
- **Task 6**: `devscene-run-driver` accepts an optional `--remote-skipped <ids>`, whose value is `none` or comma-separated ids from `("qa",)`.
- **Task 5**: on a fresh drive the driver's setup row writes and commits the ledger (`chore: Add flow-progress ledger for <branch>`) before the screen. The driver's statuses and stdout lines are unchanged:
  - `0` + `consumed:` / `next: <entry>`;
  - `3` + `stopped: <kind>` [+ `consumed:`];
  - `2` + empty.

**Where this layer stops.** The self-adopted copy `scripts/autonomous-watcher.sh` is **Task 9**'s; this task edits only the template. The plugin's step 4a, which the clause used to trigger, is retired by **Task 8**.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `autonomous-watcher.sh` — `spawn_engine`:
  - Delete `planning_clause` and its assignment. `launch_prompt` no longer carries it, and `planning_driver_ready` still sets `planning_driver=1`.
  - In the launch subshell, when `planning_driver` is `1`, run `planning_driver_run` **instead of** the first `engine_pipeline "$launch_prompt"` and take its return as `rc`. Otherwise run the engine session as today.
  - `log_stopped_background_tasks`, `record_run_analytics` and `classify_run_exit` follow unchanged.
- [ ] `autonomous-watcher.sh` — `planning_driver_run`:
  - Drop its `<setup_rc>` parameter and the three checks that read a setup session's leftovers: the non-zero `setup_rc` return, the `PAUSE_ACK` return, and the unanswered-question loop. Also drop the "the setup session left no ledger" log and return.
  - The driver itself parks on an open question (`host/setup_run.py`) and writes its own pause (`run_records.write_pause`, `PAUSE_ACK` included).
  - Append `--remote-skipped qa` to `driver_args` exactly when `job_qa_remote_skipped task` succeeds.
  - Its log line `planning driver: '<branch>' set up; driving its planning with <root>` loses *"set up; "*.
  - Its comment block now describes steps 1 and 2 of the sequence.
- [ ] `autonomous-watcher.sh` — the header:
  - `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.` → `THE SEQUENCE` becomes: the driver, then on its hand-off the engine session. Drop the *"The driver runs only after a zero setup exit with no PAUSE_ACK, no unanswered top-level question and a ledger on disk"* sentence.
  - `THE DRIVER'S ARGV` gains `[--remote-skipped qa]` and when it is passed.
  - The REPRO entry that expects *"the stub's log shows the setup session, then node sessions"* drops the setup session.
  - Re-read every other mention of the clause or the setup session in the file and bring it in line. The grep is in Verification.
- [ ] `watcher-planning-driver.test.mjs`:
  - The header's rule is now: with the key on and the launch ready, a task launch is one `uv run … devscene-run-driver --engine task` call, then, only on a hand-off to a ledger entry, one engine session. No session carries the clause. A job launch with `phases.qa` `true` passes `--remote-skipped qa`, and a local one does not.
  - Remove the agent stub's setup-session branch. Make the driver stub write the ledger the driver now creates before it answers, per `harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer write the field too"*.
  - Re-point every case that counted a setup session.
  - Add assertions on the driver's argv for `--remote-skipped qa` in the job case and its absence in the local case.
  - Keep the key-off case, one engine session, unchanged.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes. Read the `# pass` / `# fail` counts and the exit status, not a summary line.
- `grep -n 'SCRIPT-DRIVEN ON THIS LAUNCH\|setup session' cli/templates/scripts/autonomous-watcher.sh` prints no line that still has the watcher launch a setup session. Any line it does print is one the task chose to keep, and that line says why.
