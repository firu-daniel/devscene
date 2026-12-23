### Task 5 — Remove the driver-started paragraph from the docs command and its descriptions

**Goal:** No plugin file serves or describes the removed hand-off from the run driver to an engine session on a docs catalog run.

**Depends on:** Task 2, which removed the only prompt that carried `THE RUN DRIVER STARTED THIS DOCS RUN` and the test that held this command to it.

**What is true now.** With the driver on, no engine session starts on a docs run, so `/devscene:branch-start-docs-autonomous` runs only in a terminal or on a headless run the driver does not take. The driver has every entry written, reviewed and committed, the `INDEX` last, then runs the configured end-of-run checks. After a driver stop over a finished checklist with a check configured, the run is `paused` / `unfinished`, and the watcher's log line carries `the end-of-run checks are still owed`.

### Targets

- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/commands/branch-status.md`

**Work:**

- [ ] The docs command: delete the paragraph **A docs run the run driver started — after step 3.** Every run of the command now runs every step. Change nothing else in the file.
- [ ] `AUTONOMOUS_FLOW.md`, the row *Documentation entry point and its standalone loop*: on the script-driven path the driver walks the two graphs, the second for every open entry with the `INDEX` last, then runs the configured end-of-run checks, and no engine session starts.
- [ ] `branch-status.md`, the `pause_reason` `unfinished` bullet: where the newest `paused (unfinished)` line contains `the end-of-run checks are still owed`, every entry is done, so say that the resume runs the end-of-run checks, and name no `[ ]` entry. Keep the two existing cases. The line reads the same for every engine, so the new case names none.

**Verification:**

- `git grep -n "THE RUN DRIVER STARTED THIS DOCS RUN" -- plugin` prints nothing.
- `git grep -n "engine session" -- plugin/docs/AUTONOMOUS_FLOW.md` shows no claim that one builds the `INDEX` on the driver's path.
- The literal `the end-of-run checks are still owed` in `branch-status.md` matches `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit` byte for byte.
