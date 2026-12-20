### Task 15 — Launch a round's engine session at the fixes

**Goal:** Have the watcher, locally and in a GitHub job alike, tell a driven round's engine session that its fix plan is done, and run the driver only when it can read the prompts fix planning needs.

**Depends on:**

- Task 10: the driver plans the fixes and answers `next: R3` on a new round. Its exit statuses and output lines do not change, and `stopped: budget` can now come from a round.
- Task 14: on the literal `THE RUN DRIVER STARTED THIS ROUND`, the command goes to its step 7.

**Where this task stops.** The copy at `scripts/autonomous-watcher.sh` is Task 17's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `spawn_engine`, the round's `handoff_prompt`: keep `THE RUN DRIVER STARTED THIS ROUND: ` and say that its review file check, ledger, prompt-injection screen, working tree check and fix plan are done, then `Go to the command's step 7 and repeat none of them.` The pause clause stays and the resume clause stays out.
- [ ] `planning_driver_ready`, the `user_review` arm: also require `instructions/user_review_fix_plan_writing_instructions_core.md` to be readable, since the driver cuts its prompts from it. When it is not, the launch logs the reason and the engine session does the whole round, as for the other files.
- [ ] `planning_driver_run`: `drive_work` for a round becomes `round start and fix planning`, which the log line and the overload notification name.
- [ ] Update the header paragraphs this makes wrong: what the marker sends the session to, and the files a round needs.
- [ ] Tests: the hand-off prompt in a local run and in a job; `next: R3` in place of `next: R1` as a new round's answer; the overload detail's new wording; a round without the core file launching one engine session with no marker; a round whose driver answers `stopped: budget`, locally paused and in a job continued by the next one. Make the stub plugin carry the new file.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The task engine's cases, and the case with the setting off, pass with no change to what they expect.
- The tree guards `devscene.config.json` → `treeGuards` selects for `cli/templates/scripts/**` pass.
