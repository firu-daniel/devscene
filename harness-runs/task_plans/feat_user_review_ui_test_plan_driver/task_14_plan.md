### Task 14 — Launch a round's engine session with the update done

**Goal:** Make the watcher's hand-off prompt and messages say that the driver also updated the UI-test plan, and stop that prompt from asking for the update.

**Depends on:** Task 9, after which a new round's hand-off line is `next: RG`. Task 13, after which the command skips QA.0 on a round the driver started.

The watcher puts one headless-run clause into both the launch prompt and the hand-off prompt of a round. With `phases.qa` on it says `still update the UI-test plan (ledger entry RU)`. That stays right where the engine session runs the whole round, and contradicts `repeat none of them` after a hand-off. This repository's own copy, `scripts/autonomous-watcher.sh`, is Task 16's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] The round's `handoff_prompt`: its headless-run clause says `skip Phase QA's QA run (ledger entry R4) for this run, and do not start a dev server or a browser. ` The launch prompt's clause stays byte for byte.
- [ ] The round's `handoff_prompt`: `THE RUN DRIVER STARTED THIS ROUND: its review file check, ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done.`, the rest of that clause unchanged. A round's `drive_work` is `round start, fix planning, fixes and UI-test plan update`.
- [ ] `planning_driver_ready`: a round also needs `instructions/user_review_fixes_instructions_core.md` readable, since the driver cuts the writer's prompt from it. Name it in the header's **READY** list.
- [ ] `watcher-planning-driver.test.mjs`: the round hand-off fixture answers `next: RG`, over a ledger whose `RU` is ticked. Update the texts above, and add two cases: the hand-off prompt of a round with `phases.qa` on does not contain `still update the UI-test plan`; and an unreadable fixes core turns the driver off with its reason and launches the session as with the key off.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The round case with the key off still finds one engine session, whose prompt asks for the UI-test plan update.
