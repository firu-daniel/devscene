### Task 21 — Send the session to the fixes and back

**Goal:** The session of `/devscene:branch-start-user-review-fix-autonomous` starts the testers it is told to start, has a failed test round's findings fixed when a call names their list, starts the flow host again, and shows the user what stayed blocked.

**Depends on:** Task 10. After a failed test round a call prints `action: done`, `next: R4` and `findings: <absolute path>`. The call that ends the round prints `note:` lines that open `interactive test <T> is still blocked: ` or `the dev server of the interactive tests could not be checked: `.

**Where this task stops.** Task 22 rewrites the file step 6 of the command reads. This task edits only the three files below.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] The command. Its `## Context`: everything but the fixes of a failed round of interactive tests is the flow host's, the tests included; those fixes are the session's to orchestrate. Step 6 becomes: each time step 5 ends at `next: R4`, keep the path of its `findings:` line, read the fixes fork, follow it for the fixes of that list alone, and after the last one go back to step 5 at once, asking nothing and starting no test and no gate. Where the fixes halt, end as that file states. The `description:` still fits.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`: the opening sentence and step 3, which keeps the round's `<n>` and its two paths and adds the path of `findings:`. The title no longer leaves the tests out.
- [ ] The same file, step 4: item 3's list gains a line for the interactive tests, the two notes above and one that a dev server may still be running. Item 4, the session's report file, stays, since assumptions made in the fixes are still in it.
- [ ] `terminal_walk.md`: under `action: done`, a `findings:` line after `next:` names the list the citing flow has this session fix.

**Verification:**

- `grep -rn "next: R4" plugin` shows only places that also speak of the list to fix.
- No text of the three files describes starting a server, choosing a test, committing a pass or ticking `R4`.
