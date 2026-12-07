### Task 4 — Send a one-task assumption to its task file in the autonomous planning fork

**Goal:** Make the autonomous planning fork's ask-vs-assume policy record an assumption that binds one task in that task's file, and use the story index's `## Context` only for an assumption that binds every task.

**Depends on:** Task 1. It makes `plugin/agents/task-plan-writer.md` → `## Process` step 7 (a) hold `## Context` to story-level background, the bullet opening `` - `## Context` — **story-level background only.** ``, in which "the constraints that bind every task" belong. A one-task assumption is task-level spec, which that bullet sends to the per-task file. This task aligns the fork with it and restates nothing else from the bullet.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`

**Work:**

- [ ] In the **Low-stakes / reversible ambiguity** bullet, replace "(a `> Assumption:` note in the story index `## Context` or in the relevant per-task file)" with a parenthesis that puts the `> Assumption:` note in the per-task file of the task it binds, and in the story index `## Context` only when it binds every task. Keep the `> Assumption:` literal, the bold labels and the rest of the bullet byte-identical: `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy` carries this policy over by reference.

**Verification:**

- `grep -n 'Assumption:' plugin/instructions/task_plan_writing_instructions_autonomous.md` shows the edited parenthesis naming the per-task file first and Context only for an every-task assumption.
- `grep -n 'Ask-vs-assume policy' plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` still resolves to a heading that exists in the edited fork (`grep -n '^## Ask-vs-assume policy' plugin/instructions/task_plan_writing_instructions_autonomous.md`).
