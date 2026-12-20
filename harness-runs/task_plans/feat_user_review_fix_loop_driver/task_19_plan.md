### Task 19 — Let the engine session start after the fixes

**Goal:** Tell the engine session of a round the driver started that the fixes are done, so it continues at the ledger's next open entry and repeats none.

**Depends on:** Task 14, after which the driver ticks `R3` before it hands off. Its parks about a fix open `Raised by: user_review_fixes <node>`.

The session learns it from the launch prompt's text `THE RUN DRIVER STARTED THIS ROUND`, which stays byte for byte. It then runs the fixes fork, whose `## Override G` goes to the first `[ ]` entry of `## Fixing` and skips every resolved one. With the setting off, the prompt has no such text and nothing here applies.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The command, **A round the run driver started — after step 3.**: in step 7, start at the first `[ ]` entry of the ledger's `## Fixing` section. `R3` is `[x]`, so run no Phase A and dispatch no fix. The rest of the paragraph stays.
- [ ] `autonomous_pause_and_ledger.md`: in §1.4's **A round the run driver started**, `R1`, `R2` and `R3` are `[x]` and the session never flips them. In §1.5, the driver also flips `R3` when it implemented the round's fixes.
- [ ] `user_review_fixes_instructions_autonomous.md`, the **On resume** paragraph: never append a pair whose question opens `Raised by: user_review_fixes` to any dispatch. In `## Per-run statistics / Done summary`: where the driver implemented the fixes, take their assumptions from the lines opening `**Assumption:** ` in `<fix_finding_dir>`. Leave Override L's rule as it is: the driver's `chore: Flow progress R3 for <branch>` commit still comes before the UI-test plan's.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a): a pair of any `user_review_fixes` origin is never appended to the fix-plan writer's prompt.
- [ ] `AUTONOMOUS_FLOW.md`: the hands-on-review entry point row also names `flows/user_review_fixes.graph.json` and the new place the engine session starts. The ask-vs-assume paragraph says that a driven or reviewed fix has its assumptions judged by `layer-reviewer`.

**Verification:**

- `grep -rn "THE RUN DRIVER STARTED THIS ROUND" plugin` reaches the same files as before, with the literal unchanged.
- No text added here speaks about a round without that literal, so the route with the setting off reads as before.
- Each instruction file gains only what its agent must do. The description of how the driver works goes in `AUTONOMOUS_FLOW.md` alone.
