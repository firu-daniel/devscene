### Task 13 — Let the engine session start after the UI-test plan update

**Goal:** Tell the engine session of a round the driver started that the UI-test plan update is done, so it goes on at the ledger's next open entry and does not repeat it.

**Depends on:** Task 9, after which the driver resolves `RU` before it hands off. Its parks about the update open `Raised by: user_review_ui_test_plan <node>`.

The session learns it from the launch prompt's text `THE RUN DRIVER STARTED THIS ROUND`, which stays byte for byte. With the setting off the prompt has no such text, and the session runs QA.0 itself as today.

**What already holds and stays.** `## Override L` → **The D.2 UI-test plan bullet.** reads the history back to the round's `R3` commit and covers a session that did not run QA.0. The driver commits under the same subjects, so the rule gives the right answer unchanged. The core's QA.0 section, whose fenced block the driver sends, keeps its heading and its one block.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The command, **A round the run driver started — after step 3.**: `RU` is `[x]` or `[-]` as well, so also run no QA.0 and dispatch no `ui-tests-plan-writer`. The rest of the paragraph stays.
- [ ] `autonomous_pause_and_ledger.md`: in §1.4's **A round the run driver started**, `RU` is `[x]`, or `[-]` with `phases.qa` off, and the session never flips it. In §1.5, the driver also flips `RU` when it updated the round's UI-test plan.
- [ ] `user_review_fixes_instructions_autonomous.md`, **On resume**: never append a pair whose question opens `Raised by: user_review_ui_test_plan` to any dispatch, beside the `user_review_fixes` rule.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a): the same for any `user_review_ui_test_plan` origin.
- [ ] `AUTONOMOUS_FLOW.md`: the hands-on-review entry point row also names `flows/user_review_ui_test_plan.graph.json`, says what it does, and says that the engine session starts after the UI-test plan update.

**Verification:**

- `grep -rn "THE RUN DRIVER STARTED THIS ROUND" plugin` reaches the same files as before, with the literal unchanged.
- No text added to a command or instruction file speaks about a round without that literal, and each such file gains only what its agent must do.
