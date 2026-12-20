### Task 12 — Launch the run driver for user-review rounds

**Goal:** Make the watcher start every headless user-review round through the run driver when `execution.scriptDrivenPlanning` is on, locally and in a GitHub job, and tell the engine session that the round has started.

**Depends on:**

- Task 1, which edits `cli/templates/scripts/lib/harness-run-lib.sh` first.
- Task 4: `plugin/commands/branch-start-user-review-fix-autonomous.md` skips its own start when the launch prompt holds the exact literal `THE RUN DRIVER STARTED THIS ROUND`.
- Task 10: `devscene-run-driver --engine user_review` answers as the task engine's does: exit `0` with `consumed:` and `next: <entry>` or `next: done`; exit `3` with `stopped: <kind>` and optional `consumed:` and `held:` lines.

**Constraints.** With the setting off, a round launches exactly as today, apart from the headless clause below. A task launch is unchanged.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/templates/scripts/lib/harness-run-lib.sh` (the comment above `hr_script_driven_planning` only)
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/test/watcher-headless-qa-skip.test.mjs`

**Work:**

- [ ] `planning_driver_ready`: accept `user_review` beside `task`; the off reason for any other engine reads `the engine is '<engine>', not 'task' or 'user_review'`. A round needs the same flow host and runtime root, and these readable plugin files: `.claude-plugin/plugin.json`, `instructions/prompt_injection_screen.md` and `commands/branch-start-user-review-fix-autonomous.md`. It is then ready at every launch and resume, whatever its ledger holds, because each launch repeats the checks.
- [ ] `planning_driver_run`: pass `--engine "$engine"`, and ask `headless_qa_skipped` about that engine. `spawn_engine` builds a `handoff_prompt` for a round: the launch prompt without the resume clause, whose answer list may name a pair the driver already archived, and with the pause clause kept. It adds: `THE RUN DRIVER STARTED THIS ROUND: its review file check, ledger, prompt-injection screen and working tree check are done. Go to the command's step 6 and repeat none of them. `
- [ ] The headless clause: for the user-review engine, skip the QA run (`R4`) and still update the UI-test plan (`RU`); start no dev server and no browser. The clause's opening, up to `record it on the ledger's remote-skipped line, `, stays byte-identical.
- [ ] `classify_run_exit`: the arm that calls a finished ledger unfinished because end-of-run checks are owed applies to the `task` engine only, since a round runs none. Update the header's `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT` section and the function comments to the two engines.
- [ ] Tests, the stub driver writing a round's ledger for `--engine user_review`. A local round and a job round each make one driver call with that engine, then one session whose prompt holds the clause. `--remote-skipped qa` is passed with `phases.qa` on. `next: done` launches no session. A park launches none and leaves the pairs on its `held:` line at the top level. A resume of a started round calls the driver again. With the key off, one session and no clause. A clean stop over a finished round with an end-of-run check configured is not reported as checks owed. The literal is in the command file. The headless prompt names `RU`.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` and `npm test --workspace cli -- test/watcher-headless-qa-skip.test.mjs` pass, the task engine's cases unedited.
- The tree guards these files select pass.
