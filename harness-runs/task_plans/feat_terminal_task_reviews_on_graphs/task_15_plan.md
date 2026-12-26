### Task 15 — Cut the command and the session's part to what the session does

**Goal:** The command and the session's part tell the session to walk the run until the last review's fixes are committed, and then to go on in the same session with the interactive tests, the gates and the closing steps, with nothing to type in between.

**Depends on:** Task 8. The first command stays `flow-walker.sh run --engine task …`. `action: done` now means that every task and every review with its fixes is committed and the ledger's `C2f` is resolved; `next:` names the first open entry after it, `E` or `G` on a fresh run. A reviewer's question, a review that does not pass its check within the limit, a change of the user's in a review's files, a blocker, a workflow change, and a commit or push that failed or was held each come as `action: ask`.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command: `description`, `## Context` and steps 5 and 6. Step 5 plans, implements and reviews through the flow host. Step 6 runs what follows the reviews from `plan_orchestration_instructions_autonomous.md`, from the ledger entry step 5 ended at. In `## Retaining improvement observations`, step 5's calls and their `note:` lines cover the reviews too.
- [ ] The planning file, title and `## The session's part`: the flow host takes every step of the planning, the implementation and the reviews that the section does not give the session. On `action: done` every review's fixes are committed: go straight on at the entry `next:` names. The heading keeps its text and the file its name, since other files cite both.
- [ ] The same section's rule on a blocker that opens `workflow park point: ` stays, since a review's finding can raise one too.
- [ ] `## Clarification channel`: the part of a typed run the flow host drives is a task run's planning, implementation and reviews. The item on `Phase B review questions` and `Phase C2 review questions` says that the flow host reads such a pair for the reviewer, on both routes, and still judges its use by the index's `Park answer consumed:` line. Format, headings and every other item stay.

**Verification:**

- `git grep -nE "every task is committed|planning and (the )?implementation" -- plugin/commands/branch-start-plan-autonomous.md plugin/instructions/task_plan_writing_instructions_autonomous.md` finds no hand-over at the implemented plan.
- Neither file tells the session to start a reviewer on its own, read its return, commit a review or tick an entry before `E`.
- `## Ask-vs-assume policy` and `## Clarification channel — file format (canonical, single source of truth)` keep their headings, and the policy its text.
