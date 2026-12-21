### Task 15 — Launch a round's engine session after the driver's Run gates

**Goal:** Make the watcher's hand-off prompt and messages for a round say that the driver also ran the round's Run gates up to its test fixes, and make the driver ready for a round only when the plugin document it cuts the test fix plan prompts from is readable.

**Depends on:** Task 10, after which a round's hand-off line is `next: R5` after a pass and `next: RG` when the driver handed the test fixes or an `in-session` gate round to the engine session. Task 14, after which the command, on a round the driver started, runs no Phase G when `RG` is `[x]` and runs it from G.0 when it is `[ ]`.

**Where this task stops.** The round's launch prompt, the task engine's prompts and everything with the key off stay byte for byte. This repository's own copy, `scripts/autonomous-watcher.sh`, is Task 17's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] The round's `handoff_prompt`: `THE RUN DRIVER STARTED THIS ROUND: its review file check, ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done, and so are its Run gates as far as its test fixes.` The rest of that clause stays, `THE RUN DRIVER STARTED THIS ROUND` byte for byte.
- [ ] A round's `drive_work` is `round start, fix planning, fixes, UI-test plan update and Run gates`.
- [ ] `planning_driver_ready`: a round also needs `instructions/plan_orchestration_instructions_core.md` readable, since the driver cuts the test fix plan writer's and the architecture gate's prompts from it. Name it in the header's **READY** list beside the round's other files.
- [ ] `watcher-planning-driver.test.mjs`: the round hand-off fixture answers `next: RG` over a ledger whose `RU` is ticked and `RG` open, and a second answers `next: R5` over one whose `RG` is ticked; each launches one engine session with the new hand-off text. Add a case: an unreadable `plan_orchestration_instructions_core.md` turns the driver off for a round with its reason and launches the session as with the key off.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The round case with the key off still finds one engine session, whose prompt has no `THE RUN DRIVER STARTED THIS ROUND`.
