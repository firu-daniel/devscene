### Task 6 — Hold the `**Assumption:**` line aligned across the three agents

**Goal:** A static check fails when the assumption record's literal, or the reviewers' shared read sentence, drifts between the agent that writes the line and the two that read it — the check `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … the same change ships the static check that holds the two aligned"* requires.

**Depends on:** Task 3 and Task 4.
- Task 3 put the writer's paragraph **Ask or assume.** in `plugin/agents/layer-implementer.md`, recording `**Assumption:** <…>` lines, and the same literal in `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`.
- Task 4 appended to step 2 of `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` the same sentence, beginning `Then grep \`<state_dir>/task_plans/<branch>/\` for every line opening \`**Assumption:** \``.
This task changes none of those files; it only reads them.

**Why this `cli` task ships after the `plugin` tasks.** It asserts on text Tasks 3 and 4 write, and no task depends on a later one; every other task keeps the configured layer order.

### Targets

- `cli/test/assumption-line-corpus.test.mjs` (new)

**Work:**

- [ ] Open the file with the header `.claude/context/conventions.md` → `## The testing bar` requires: the rule it enforces — the `**Assumption:** ` literal `layer-implementer` writes is the one both branch reviewers grep for, and the two reviewers carry their read sentence byte-identical — and what it deliberately does not cover (whether a reviewer acts on the lines; that is behaviour no static check reaches).
- [ ] Read the three agent files and the policy file as read-only test input by repo-relative path (the suite runs from `cli/`; resolve the repository root the way an existing corpus suite such as `cli/test/must-fix-triggers-corpus.test.mjs` does — read it first and copy its shape). Assert: `layer-implementer.md` contains the paragraph label `**Ask or assume.**` and the literal `**Assumption:** `; the policy file contains `**Assumption:** `; each reviewer contains exactly one line holding the read sentence; and the sentence extracted from `branch-reviewer.md` equals the one from `skeptic-reviewer.md`.
- [ ] One case per clause above, each failing with a message that names the file and the missing or differing text. Use `node:test` and `node:assert/strict`; plant nothing and write nothing inside the checkout.
- [ ] No `treeGuards` entry is owed: the suite reads four fixed files, not a tree (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 8's boundary).

**Verification:**

- `npm test --workspace cli -- test/assumption-line-corpus.test.mjs` passes.
