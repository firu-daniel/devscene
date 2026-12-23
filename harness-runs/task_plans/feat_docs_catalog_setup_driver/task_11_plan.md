### Task 11 — Launch the driver for a docs catalog run from the watcher

**Goal:** Make every ready launch and resume of a docs catalog run call the run driver first, and then start the engine session with a prompt that says the start is done.

**Depends on:** Task 6, whose `devscene-run-driver --engine docs` answers `0` with `consumed:` then `next: checklist`; `3` with `stopped: <kind>`; or `2` with stderr `run-driver: no docs checklist at <path>`. `planning_driver_run` already parses all three. Task 10, whose `plugin/commands/branch-start-docs-autonomous.md` skips the checklist check and the screen where the prompt carries `THE RUN DRIVER STARTED THIS DOCS RUN`.

**Where this task stops.** How the finished run is classified, and the job-mode cases, are Task 12's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] In `planning_driver_ready`, add the `docs` engine. It needs `phases.docs` `true` in the main checkout (`hr_phase_enabled "$MAIN_REPO" docs`), otherwise the off reason is `phases.docs is not true`. Its plugin files are `.claude-plugin/plugin.json`, `instructions/prompt_injection_screen.md` and `commands/branch-start-docs-autonomous.md`. It is then ready whatever any ledger says, as a round is. An unknown engine's reason becomes `the engine is '<engine>', not 'task', 'user_review' or 'docs'`.
- [ ] In `spawn_engine`'s docs branch, build `handoff_prompt` from the same text as `launch_prompt`, the pause clause included, with this added after the untrusted-data sentence: `THE RUN DRIVER STARTED THIS DOCS RUN: its checklist check and prompt-injection screen are done. Go to the command's step 5, start at the checklist's first entry still marked [ ] and repeat neither.` `launch_prompt` stays byte for byte what it is, so a launch with the driver off is today's.
- [ ] In `planning_driver_run`, set `drive_work` to `docs run start` for this engine, so an overload pause names it.
- [ ] Update the header's `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.` block and the comments on the three functions: the engines covered, the sequence, `--engine <task|user_review|docs>`, the readiness conditions, and the new sentence with the plugin file that reads it.
- [ ] In the suite, give `pilotFixture` a docs run with a committed checklist, `phases.docs` on and the three plugin files, and have the `uv` stub write no ledger for `--engine docs`. Replace the case *"a docs run with the key on: no driver call"*. Cover: one driver call with `--engine docs`, no `--remote-skipped` with `phases.qa` on, then one session carrying the new sentence; a pause resume, whose prompt keeps the pause clause; the key off, and `phases.docs` off, each one engine session with today's prompt; an unreadable command file; exit `2`, which launches no session and marks the run `failed`; an overload pause's notification; and that the plugin command names the sentence's opening in backticks. Update the header.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes, its `task` and `user_review` cases unchanged.
- The key-off case compares the docs prompt with a literal written in the suite, which shows that launch is as today.
- No file under this repository's own `scripts/` changes.
