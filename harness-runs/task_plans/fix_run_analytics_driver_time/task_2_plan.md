### Task 2 — Record the stop of a launch the watcher kills

**Goal:** Close the work interval of a launch the watcher itself tears down, because the killed subshell never reaches its own `stop` line.

**Depends on:** Task 1, which adds `record_work_event <branch> <log_path> <start|stop>` to `autonomous-watcher.sh`. It appends `{"event":"stop","at":"<UTC ISO, whole seconds>Z"}` to `${log_path%.log}.work-intervals.jsonl`, always returns 0 and logs a failed append. Task 1 calls it inside `spawn_engine`'s launch subshell only.

**Where this task stops.** A run whose process vanished on its own (a host crash, a reboot) gets no stop here: `reconcile_stale_runs` sees it later and does not know when it died. Task 3 bounds that interval when it reads the file. A second `stop` after a launch already wrote its own is harmless, because Task 3 ignores a `stop` with no open `start`.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-stall-host-sleep.test.mjs`
- `cli/test/watcher-push-refusal.test.mjs`

**Work:**

- [ ] `autonomous-watcher.sh` → `check_stalled_runs`: in the kill tier, record a `stop` for the branch right after the subshell and its captured descendants are signalled, before the placeholder sweep and the give-up tests, so both the give-up arms and the restart arm have it. The restart's own `start` comes from `spawn_engine`. Leave the marked order of the kill lines as it is.
- [ ] `autonomous-watcher.sh` → `check_push_refusals`: record a `stop` after the kill, only when a live process was signalled. `log_path` is resolved after the kill today; resolve it before the call.
- [ ] `autonomous-watcher.sh` header: in Task 1's paragraph on the intervals file, add that the two teardown passes write the stop for the launch they kill, so the time a hung launch was silent still counts as working time: the run was neither parked nor paused.
- [ ] Tests: extend an existing kill case in each of the two suites rather than adding a fixture.

**Verification:**

- `watcher-stall-host-sleep.test.mjs` passes: in the case `(c) a genuinely hung run with no host sleep is killed on the pass, as before`, the intervals file holds one `start` before the kill, and `start`, `stop` after it.
- `watcher-push-refusal.test.mjs` passes: in the case where the tick pass stops a running session, the intervals file ends in `stop` and holds exactly one `start`.
