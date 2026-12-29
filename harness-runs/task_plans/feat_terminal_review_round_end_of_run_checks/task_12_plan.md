### Task 12 — Tell the session about a round's checks

**Goal:** The session of a typed round knows that the flow host runs the end-of-run checks, and shows the user at the end what they fixed and which fixes were not pushed.

**Depends on:** Task 4. The last call of a round prints what the checks did as `note:` lines before its action:

- `<name>: running the check <script>`, and `<name>: running the fix <script>`;
- `end-of-run fixes committed: <sha> <subject>`, or `the end-of-run fixes commit landed although the commit wrapper reported an error`;
- `workflow file put back to what HEAD holds: <path>`;
- `the push did not land: <value>`.

A question of the checks comes as `action: ask`, which `plugin/instructions/terminal_walk.md` already covers. The first call of a session no longer says that the round was already finished when it only finished the checks.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] In the command, `## Context`: the list of what is the flow host's ends with the closing steps and the end-of-run checks.
- [ ] In the round's session file, `## The session's part`: the opening paragraph names the checks beside the closing steps.
- [ ] In step 4, item 3, the list of notes to show word for word gains an item on the end-of-run checks: a fix that ran, the commit of the fixes, a workflow file that was put back, and a push that did not land after them. A check that merely ran is not shown. The calls before a question count, as the item already says, so what an earlier call fixed is shown too.
- [ ] In the task run's session file, `## Clarification channel — file format (canonical, single source of truth)`, the item **Any other origin, user-review-fix flow** also lists the pairs of the end-of-run checks among those the flow host reads.

**Verification:**

- Each added sentence is one the session acts on. How the checks work, and why, goes into none of these files.
- The quoted `note:` words agree with the `Final`s of `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`.
- `git grep -n "closing steps included" -- plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` finds nothing.
- No heading changes, so no file that cites one of these three has to change.
