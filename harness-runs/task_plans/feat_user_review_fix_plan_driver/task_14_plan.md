### Task 14 — Let the engine session start at implementing the fixes

**Goal:** When the run driver planned the round's fixes, have the engine session go straight to implementing them and repeat none of the planning.

**Background.** The driver hands a round off only once the ledger entries `R1` and `R2` are resolved, so the session's first open entry is `R3` or a later one. The launch prompt marks such a session with `THE RUN DRIVER STARTED THIS ROUND` (Task 15 keeps that literal). Without the marker, the session plans the fixes as it does today. That happens when the setting is off, and when it is on but the driver could not run for that launch.

**Where this task stops.** It changes what the plugin's files tell the session. The launch prompt is Task 15's.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The command, **A round the run driver started — after step 3.**: skip steps 4, 5 and 6 and the screen, resolve `<fix_plan_path>` and `<fix_finding_dir>` for the active round by the fix-plan core's `## Flow` steps 2 and 3, and go to step 7. Say in the `## Resolved values` note that those two paths come from there on such a round, where it now says step 6 resolves them.
- [ ] The ledger document: §1.4's **A round the run driver started** says that the fix plan is already written, reviewed and committed, so `R1` and `R2` are `[x]` and the session never flips them. §1.5's sentence on what the driver flips gains `R1` and `R2`, when it planned the round's fixes.
- [ ] The fix-plan fork, for a session that plans the fixes after a driver launch did not finish them: in `## Override 2` (a), add this phase's driver-raised origins, a `question_<n>.md` whose `Raised by:` line opens `user_review_fix_planning fix_plan_writer` or `user_review_fix_planning fix_plan_round`, and that of either gate node, `business_parity_review` or `architecture_review`. Any other `user_review_fix_planning` origin is a failed call of the driver's and is never appended. Remove from `## Override 4` the sentence sending a driver-started round to §1.4, if the fork is no longer read on such a round.
- [ ] `AUTONOMOUS_FLOW.md`, the hands-on-review entry point row: on the script-driven path the driver also walks `flows/user_review_fix_planning.graph.json`, has the fix plan written, reviewed and committed, and the engine session starts at implementing the fixes.
- [ ] State each instruction once, as what the session does. Put no account of how the driver works in the command or the two instruction files.

**Verification:**

- `git grep -n "RUN DRIVER STARTED" -- plugin` shows the literal unchanged in the command.
- Read as the session on a driven round: no step reads the fix-plan fork, dispatches the writer or a reviewer, or flips `R1` or `R2`. Read without the marker: every step runs as before.
- The tree guards `devscene.config.json` → `treeGuards` selects for `plugin/**/*.md` pass.
