### Task 15 — Take the fixes out of the session's instructions

**Goal:** Leave the session of a typed task run only what it does itself: issue the commands, start the agents it is given, pass on what they return, and talk to the user.

**Depends on:** Task 9: `run` and `returned` of a task run print no `next:` line and no `findings:` line. A user-review round's calls still end once with `next: R4`.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] The command:
  - `description:` and `## Context` say that the flow host runs the whole run, and that the session starts the agents it names, hands back their returns and puts its questions to the user;
  - step 5 ends the run in every case, and step 6 is gone;
  - drop from `## Resolved values` and from step 1 what only the removed step used, such as `<app_dir>` and the bindings of the implementation fork;
  - `## Hard boundary` keeps its prohibitions.
- [ ] `task_plan_writing_instructions_autonomous.md`, `## The session's part`: the flow host takes every step of the run. Remove step 3, on `next: E`, and renumber; the last step holds for `action: done`. The rules that bind every step stay, the one on a workflow change to be applied by hand included, which now also covers a finding of the interactive tests.
- [ ] The same file, `## Clarification channel — file format (canonical, single source of truth)`: the flow host writes the question files of a typed task run throughout. The exception for the interactive tests of a user-review round stays.
- [ ] `terminal_walk.md`: remove the sentence on a `findings:` line under `action: done`. The rules on `next:` stay for the user-review round, whose instructions cite this file.
- [ ] Keep the literal `workflow park point: ` and the heading `### Workflow change (applied by hand)` in the second file, which `cli/test/workflow-park-point-corpus.test.mjs` reads there.

**Verification:**

- `git grep -nE "findings:|next: E|plan_orchestration_instructions_autonomous" -- plugin/commands/branch-start-plan-autonomous.md plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/terminal_walk.md` prints nothing.
- Every step number and heading these files cite exists.
