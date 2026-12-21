### Task 14 — Tell the engine session what the driver did in a round's Run gates

**Goal:** Tell the engine session of a round the run driver started that the driver ran the round's Run gates up to its test fixes, so it starts at the ledger's next open entry, makes and reviews the open test fixes when `RG` is still open, and never reads the driver's Run gates answers in another phase.

**Depends on:** Task 10, after which the driver resolves `RG` on a pass and hands off at `RG` when the round's committed test fix plan has open findings or the launcher answered `in-session`. Its parks open `Raised by: user_review_run_gates <node>`.

The session learns that the driver started the round from the launch prompt's text `THE RUN DRIVER STARTED THIS ROUND`, which stays byte for byte. With `execution.scriptDrivenPlanning` off the prompt has no such text, and the session runs the round's Run gates itself as today.

**What already holds and stays.** Phase G's G.0 derives the round, its arm and its pending answers from the tree, so a session entering at `RG` finds the committed plan on its `fix` arm and makes the fixes through row `G.4` with per-unit review on; the launcher reuses a finished verdict. `## Override G` keeps the session's `RG` flip, and the core's D.2 Run gates bullet counts `N` and `X` off this round's `<gate_key>` indices, so both stay true. Write only what the session must do differently, as direct instructions, and nothing about how the driver works.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The command, **A round the run driver started — after step 3.**: where `RG` is `[x]`, also run no Phase G and dispatch no `test-fix-plan-writer`; where `RG` is `[ ]`, run Phase G from its G.0. The rest of the paragraph stays.
- [ ] `autonomous_pause_and_ledger.md`: in §1.4's **A round the run driver started**, `RG` is `[x]` when the driver's gates passed, and otherwise `[ ]` for the session's own Phase G to flip. In §1.5, the driver also flips `RG` when the round's gates passed in its drive.
- [ ] `user_review_fixes_instructions_autonomous.md`, **On resume**: never append a pair whose question opens `Raised by: user_review_run_gates` to any dispatch, beside the `user_review_fixes` and `user_review_ui_test_plan` rule.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a): the same for any `user_review_run_gates` origin.
- [ ] `AUTONOMOUS_FLOW.md`: the hands-on-review entry point row also names `flows/user_review_run_gates.graph.json`, says that the driver runs the round's gates and its test fix plan, and says where the engine session starts.

**Verification:**

- `grep -rn "THE RUN DRIVER STARTED THIS ROUND" plugin` reaches the same files as before, with the literal unchanged.
- `grep -rn "user_review_ui_test_plan" plugin/instructions` and `grep -rn "user_review_run_gates" plugin/instructions` list the same two files.
- No added sentence speaks about a round without that literal, and each states only what its reader must do.
