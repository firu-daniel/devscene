# Review plan meta-review — iteration 0

## Should Fix

1. **The fix does not say what starts the allowance again when the command is typed again in the same conversation** — refers to review finding #1. File: `finding_1.md`, item 1 of its **Fix.**
   The replacement bullet records the start "The first time a `findings:` line sends this session here" and keeps it "for every later list too". After a halt at the limit, a user may type the command again in the same terminal conversation. Read as the conversation, "this session" keeps the old start there, and the first dispatch halts again. The finding itself says that before this branch such a halt "was left by typing the command again". This is a Should Fix because the corpus says a halt "ends the session", so the text can also be read as giving the retyped command a new start. Confirmed by reading `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_core.md` and `plugin/commands/branch-start-user-review-fix-autonomous.md`; not executed.
   **Fix:** in `finding_1.md`, have the bullet record the start the first time a `findings:` line sends the session here after the user typed the command, and keep it until the user types the command again.

2. **The index gives no clean-pass rationale for the `cli` and `general` layers** — refers to Structure. File: the index, `## Context`.
   The diff changes both layers. The Context names the new graph and says the documentation was read lightly, but states no conclusion drawn from `.claude/context/cli.md` or `.claude/context/conventions.md`. This is a Should Fix because no wrong result follows that can be checked: the committed code and architecture reviews cover both layers, and their findings there are fixed.
   **Fix:** add one sentence to the index's `## Context` saying what was checked in the two layers and that it held, or that they were left to the committed reviews.
