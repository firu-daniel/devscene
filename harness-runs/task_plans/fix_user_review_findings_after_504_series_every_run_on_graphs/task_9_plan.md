### Task 9 — Hold the new park-point literals with the corpus test

**Goal:** `cli/test/workflow-park-point-corpus.test.mjs` fails when a file that carries one of the workflow park point's literals loses or rewords it, the files this branch adds included.

**Depends on:**

- **Task 1**: `plugin/agents/task-plan-writer.md` → `## Process` gives a park point's manual step the opening `` `Workflow change (Task <K>): ` ``.
- **Task 8**: `plugin/commands/branch-answer.md` carries `workflow park point: `, and `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` carries it together with `### Workflow change (applied by hand)`, as `plugin/instructions/task_plan_writing_instructions_autonomous.md` already does.

**Who registers it.** The suite is a tree guard. Task 11 adds the `treeGuards` entries of `devscene.config.json` for the two files it starts to read.

### Targets

- `cli/test/workflow-park-point-corpus.test.mjs`

**Work:**

- [ ] Add constants for the two files and for the opening, `Workflow change (Task <K>): `.
- [ ] The blocker-prefix case also covers `branch-answer.md` and the user-review instructions, and the section-heading case also covers the user-review instructions.
- [ ] A new case: the writer's `## Process` section contains the opening, and the reviewer's sole **No task commits a workflow edit.** line names `Manual setup required:`, which is where it grades it.
- [ ] The header: add that the Python copies of these literals are held by `devscene-flow-host/tests/test_workflow_change.py` and `devscene-run-report/tests/test_task_run_review.py`, and drop nothing else from *Not covered*.

**Verification:**

- `npm test --workspace cli -- test/workflow-park-point-corpus.test.mjs` passes with no failure.
- Each literal is declared once in the file, as a constant.

**Deviations from plan:**

- The new case also asserts that the reviewer's **No task commits a workflow edit.** line contains the opening, `Workflow change (Task <K>): `: that line carries it, and the Goal covers every file that carries a literal.
