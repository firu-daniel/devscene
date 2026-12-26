### 1. Leave the fix-plan paths to the core and the calling command

**Site:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Resolved values`, *"except these two. Take them from the round `<n>` in the ledger's first line"*, with its two bullets; and `## What this file does NOT redefine`, *"Seven changes apply: `## Resolved values` takes `<fix_plan_path>` and `<fix_finding_dir>` from the ledger's round"*.

**Problem.** This change makes the fork derive `<fix_plan_path>` and `<fix_finding_dir>` itself. Both already have an owner:

- `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup (once per session)` says that each is *"passed in by the calling command — use that path verbatim"*, and of the index: *"The calling command resolved the round; do NOT re-resolve it."* The fork now tells the same session to resolve it.
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part` step 3 states the same derivation, from the same ledger line, with the same two suffix rules. `plugin/commands/branch-start-user-review-fix-autonomous.md` step 6 passes its result into this fork.

The rules it breaks, in `.claude/context/plugin.md`:

- `## The placeholder vocabulary`: every `<…>` name that is not a binding *"resolves from the flow's own entry core `## Setup`"*.
- `## Writing agent prose`: *"Each rule is stated once."*

The plan's reason, *"so a session that resumes here reaches the same files"* (Task 23), does not need the second derivation. The only command that loads this fork reaches it from its step 5, on a resume too, and that step has resolved both paths by then.

Both derivations give the same paths today, so nothing fails, which is why this is a Should Fix. A later change to the path rule would have to be made in both files.

**Fix**, all in `plugin/instructions/user_review_fixes_instructions_autonomous.md`:

- [ ] In `## Resolved values`, end the path-placeholder sentence at "resolve from the core's `## Setup (once per session)`." Delete *", except these two. Take them from … the calling command passes them by the same rule:"* and the two bullets for `<fix_plan_path>` and `<fix_finding_dir>`. Keep the sentence that introduces the token table.
- [ ] In `## What this file does NOT redefine`, change "Seven changes apply" to "Six changes apply" and delete the clause "`## Resolved values` takes `<fix_plan_path>` and `<fix_finding_dir>` from the ledger's round, ".

Change nothing in the core, in the calling command or in `user_review_fix_plan_writing_instructions_autonomous.md` step 3, which stays the one place the derivation is stated for this flow.
