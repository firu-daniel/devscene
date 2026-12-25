### Task 14 — Cut the command and the session's part to what the session does

**Goal:** The command and the session's part tell the session to walk the run until every task is committed, and then to go on with the reviews in the same session, with nothing to type in between.

**Depends on:** Task 7. The first command stays `flow-walker.sh run --engine task …`. `action: done` now means that every task is committed and the ledger's `A` is ticked; `next:` names the first open entry after it. An implementer's blocker, a workflow change to make by hand, and a commit or push that failed or was held each come as `action: ask`.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command: `description`, `## Context` and steps 5 and 6. Step 5 plans and implements through the flow host, step 6 runs the reviews and everything after them from `plan_orchestration_instructions_autonomous.md`, from the ledger entry step 5 ended at. The two halves under `## Context` become the flow host's part and the session's. In `## Retaining improvement observations`, step 5's `note:` lines cover the implementation too.
- [ ] The planning file, title and `## The session's part`: the flow host takes every step of the planning and of the implementation that the section does not give the session. On `action: done` every task is committed: go straight on at the entry `next:` names. The heading keeps its text, since other files cite it, and the file keeps its name.
- [ ] The same section gains one rule for a question that quotes a blocker opening `workflow park point: `: also show the `### Workflow change (applied by hand)` section of the file the blocker names, copied verbatim. Tell the user to commit that change on the run's branch, on top of its tip in this checkout, and push it by hand, and to answer only then, since an answer alone changes nothing.
- [ ] `## Clarification channel`: the part of a typed run the flow host drives is a task run's planning and implementation; the item **Any other origin, task flow** says that the flow host reads such a pair for the agent or step its origin names, and that the session reads one only for a step it runs itself. Format, headings and every other item stay.

**Verification:**

- `git grep -nE "plan is committed|committed plan" -- plugin/commands/branch-start-plan-autonomous.md plugin/instructions/task_plan_writing_instructions_autonomous.md` finds no hand-over at the plan.
- Neither file tells the session to pick a task, build an implementer's prompt, commit a task or tick `A`.
- `## Ask-vs-assume policy` and `## Clarification channel — file format (canonical, single source of truth)` keep their headings, and the policy its text.
