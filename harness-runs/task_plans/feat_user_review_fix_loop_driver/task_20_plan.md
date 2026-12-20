### Task 20 — Launch a round's engine session at its next open step

**Goal:** Make the watcher's launch prompt and messages say that the driver also implemented the round's fixes.

**Depends on:** Task 14, after which the driver's hand-off line is `next: RU`, or a later entry, on a new round. Task 19, after which the command starts its step 7 at the ledger's first open `## Fixing` entry.

The watcher already launches the session on any ledger id the driver names, and `next: done` still launches none. Only the texts change. This repository's own copy, `scripts/autonomous-watcher.sh`, is Task 22's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `handoff_prompt` for a round: `THE RUN DRIVER STARTED THIS ROUND: its review file check, ledger, prompt-injection screen, working tree check, fix plan and fixes are done. Go to the command's step 7, start at the ledger's first open entry and repeat none of them.` The literal before the colon stays byte for byte.
- [ ] `planning_driver_run`: a round's `drive_work` is `round start, fix planning and fixes`.
- [ ] The header comment that says the command goes to its step 7, implementing the fixes: it now goes there at the ledger's first open entry.
- [ ] `watcher-planning-driver.test.mjs`: the round hand-off fixture answers `next: RU`, over a ledger whose `R3` is ticked. Update the two texts above where the suite states them, and keep the case that holds the literal equal to the command's.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- The case for a round with the key off still finds one engine session that is not told the round has started.
