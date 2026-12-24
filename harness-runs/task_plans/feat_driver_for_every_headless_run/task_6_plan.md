### Task 6 — Have every headless launch take the run driver

**Goal:** `autonomous-watcher.sh` runs the driver on every ready launch and resume of the task, user-review and docs engines, locally and in a job, without reading `execution.scriptDrivenPlanning`.

**Depends on:** Task 5, which gives every other watcher suite an empty `CLAUDE_CONFIG_DIR`, so their launches stay on the stubbed engine session.

**What does not change.** The readiness conditions, each not-ready reason and its text, the `planning driver off for '<branch>': <reason>` line, the engine session that follows it, every hand-off, the driver's arguments, and every name containing `planning` or `driver`. A later branch removes the fallback; do not remove it here.

**What later tasks take from here.** Task 7 deletes `hr_script_driven_planning` from the run library, which has no caller after this task. Tasks 14 and 18 cite the watcher header's section by its new first line, exactly: `EVERY HEADLESS RUN TAKES THE RUN DRIVER.`

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `spawn_engine`: delete `planning_key`, the `hr_script_driven_planning` call and its two arms. Every launch asks `planning_driver_ready`: ready sets `planning_driver=1`, anything else logs the `planning driver off for` line with `PLANNING_DRIVER_OFF_REASON`.
- [ ] `planning_driver_ready`: make its first check `hr_config_load "$MAIN_REPO"`, and answer 1 with the reason `devscene.config.json could not be read` when it fails. That keeps today's fallback for an unreadable configuration, which the deleted arm handled. Drop *"The caller has already read the key as on"* from its comment.
- [ ] The comments: replace the header section `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.` with `EVERY HEADLESS RUN TAKES THE RUN DRIVER.`, delete its **THE SWITCH** bullet, and drop the setting from **READY only when**, keeping every other condition. Update each comment that cites the old section name or says *the pilot*, *with the pilot on* or *with the key off* (`git grep -n -i "pilot\|scriptDrivenPlanning" -- cli/templates/scripts/autonomous-watcher.sh` lists them), and the header's REPRO block, whose fixture no longer needs the `execution` line.
- [ ] `watcher-planning-driver.test.mjs`, the cases that turned the driver on or off: `pilotFixture`'s `key` defaults to `null` (absent) and accepts any JSON value. Replace the *key absent*, *key false* and *key not a boolean* cases with one table over absent, `true`, `false`, `'true'` and `1`, each run for the task, user-review and docs engines: the driver is called and no off line is logged. Add a job case with the key absent.
- [ ] The same suite, the cases that used the key only to reach an engine session (a round, a docs run, a finished docs checklist with a check configured, and the placeholder manifest with no plugin entry): reach it with `driverScript: false` instead, and expect the off line. Keep what each asserts about the prompt, the record and the manifest. Add a case for the unreadable configuration by sourcing the watcher and calling `planning_driver_ready` over a broken `devscene.config.json`. Rewrite the header's rule, and drop *key on* from the case names.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The cases for a missing `devscene-run-driver`, a missing workspace file, a missing plugin file, an unresolved runtime root and `phases.docs` off pass with their expected reasons unedited.
- `git grep -n -i "scriptDrivenPlanning\|hr_script_driven_planning\|pilot" -- cli/templates/scripts/autonomous-watcher.sh` prints nothing.
- `scripts/autonomous-watcher.sh`, this repository's own copy, is unchanged: it is re-rendered after the merge.
