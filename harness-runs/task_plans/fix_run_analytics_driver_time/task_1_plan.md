### Task 1 — Record each launch's start and stop in the watcher

**Goal:** Make the run watcher write down when each launch of a run starts working and when it stops, so later tasks can compute a wall time that includes gate rounds, function nodes and the time between sessions, and excludes parks and pauses.

**Where this task stops.** It writes the file for launches that end by themselves. A launch the watcher kills is Task 2's. Reading the file is Task 3's: `run-analytics.sh` is not changed here.

**The file (this task defines it; Tasks 2 and 3 use it as stated).**

- Path: `${log_path%.log}.work-intervals.jsonl`, beside the run's `<branch>.log` and `<branch>.stream.jsonl`, in the main checkout's `<state_dir>/autonomous_logs/`.
- One compact JSON object per line, appended, never rewritten: `{"event":"start","at":"2026-12-13T08:27:55Z"}` or `{"event":"stop","at":"2026-12-13T10:25:56Z"}`.
- `at` is UTC at whole seconds, from `date -u '+%Y-%m-%dT%H:%M:%SZ'`. The registry's `started_at` is local time and is not used.
- The file accumulates over every launch on the branch, later user-review rounds included.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-work-intervals.test.mjs` (new)
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/templates/state-dir/autonomous_logs/README.md`

**Work:**

- [ ] `autonomous-watcher.sh`: add `record_work_event <branch> <log_path> <start|stop>` near `record_run_analytics`, appending one line in the form above. It always returns 0. A failed append is one `log` line naming the branch and the file, and changes no status, exit code or notification. It writes nothing to stdout.
- [ ] `autonomous-watcher.sh` → `spawn_engine`: inside the launch subshell, call it with `start` right after `cd "$worktree" || exit 97`, and with `stop` right after `rc=$?`, before `log_stopped_background_tasks` and `record_run_analytics`. `rc` must still be the engine's or the driver's own status. All launch paths, job mode included, pass through these two lines, so add no other call for them. A launch `spawn_refuse` refuses writes nothing.
- [ ] `autonomous-watcher.sh` header: beside the paragraph on `record_run_analytics`, state the file, its two events, that a launch is one interval because a park, a pause by a person or a usage limit, and a completed run all end the launch subshell, and that the stop is written before the analytics step reads the file. Add the file to the job-mode `RUN ANALYTICS` bullet: in a job it lives on the runner, and what it holds survives through the committed record.
- [ ] Tests. New `watcher-work-intervals.test.mjs`, built on `createWatcherFixture`, its header opening with the rule it enforces; cases under Verification. In `watcher-planning-driver.test.mjs`, add one case for a driver that hands off `next: done` with no engine session: extend the stub `uv` to save a copy of the intervals file when it is called, and assert that copy ends in an open `start` and the file after the pass ends in that `start` followed by one `stop`.
- [ ] `cli/templates/state-dir/autonomous_logs/README.md`: name `<branch>.work-intervals.jsonl` among a run's files and say what it holds and who reads it (the run analytics). Correct the sentences that count a run's files as two or a pair.

**Verification:**

- `watcher-work-intervals.test.mjs` passes, asserting events and their order, and never a duration:
  - a first launch leaves exactly `start`, `stop`, and both `at` values match `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$`;
  - a run that parks and is answered leaves `start`, `stop`, `start`, `stop`, and the file ends in `stop` while the run is parked;
  - the same holds for a run paused by hand (the stub writes `PAUSE_ACK`, then a `RESUME` is dropped) and for one whose record carries `paused_by: usage`;
  - the same holds for a completed run followed by a user-review launch on the same branch;
  - with `run-analytics.sh` replaced by a recorder that copies the intervals file, the copy already ends in `stop`;
  - with the intervals path made a directory, the run's status and notifications equal those of an undisturbed run, and one watcher-log line names the failure.
- `watcher-planning-driver.test.mjs` passes, the new case showing that time the driver works with no session open lies inside an interval.

**Deviations from plan:**

- **Assumption:** "one watcher-log line names the failure" is read per failed append, as the Work bullet states it. With the intervals path a directory, both the `start` and the `stop` fail, so a launch logs two lines, each naming its event, and the test asserts exactly those two. Reversible: only the log line and that assertion would change.
