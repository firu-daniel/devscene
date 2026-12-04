### Task 3 — Grade a task that commits a workflow edit as a Must Fix

**Goal:** Make `task-plan-reviewer` fail a plan that puts a change to a file under the repository root's `.github/workflows/` into a task's commit, and hold a workflow park point to the form the writer plans it in — so the reviewer that passed the adopter's plan in the prompt's evidence would now stop it.

**Depends on:** Task 2, which adds to `plugin/agents/task-plan-writer.md` → `## Process` step 5 the checklist item labelled **`**Workflow edits:**`**: no task's `### Targets` or `**Work:**` names a root `.github/workflows/` file; such a change is a **workflow park point** — its own readiness entry (layer: the longest of `.github/workflows`, `.github`, `"."` in `<layer_path_map>`; `_(points: 5)_`; after the tasks it needs, before the tasks that need it) whose per-task file carries a `### Workflow change (applied by hand)` section with the exact change per path, `### Targets` reading `none — this task changes no file`, one `**Work:**` bullet citing `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**, and a `manual_setup` entry. This task **cites** that item by its label and restates none of it, as the reviewer already does for the writer's `**Scope closure:**` bullet.

**Source:** `plugin/agents/task-plan-reviewer.md` → `### Architecture (Must Fix)`.

**Where this task stops.** It grades plans only. What the implementer does with a park point is Task 1's, and the question the run parks with is Task 4's.

### Targets

- `plugin/agents/task-plan-reviewer.md` — one new bullet under `### Architecture (Must Fix)`, and one clause in `### Per-task-file structure`.

**Work:**

- [ ] Under `### Architecture (Must Fix)`, after the **No task targets a conventions document** bullet, add a bullet labelled **`**No task commits a workflow edit.**`**: a per-task file whose `### Targets` or `**Work:**` names a file under the repository root's `.github/workflows/` and carries no `### Workflow change (applied by hand)` section is a **Must Fix** — the change is a workflow park point, graded against `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → the `**Workflow edits:**` item; and a park point whose section does not state the exact change per path, whose `### Targets` names a file, or whose readiness entry precedes a task its change needs or follows a task that needs it, is the same **Must Fix**. A `workflows/` directory anywhere but the repository root is an ordinary path and never this finding.
- [ ] In `### Per-task-file structure`, extend the clause *"a file-touching task with none is a Must Fix"* so a workflow park point's `### Targets` reading `none — this task changes no file` is named as correct, never that finding.
- [ ] Leave `### Must Fix triggers` unchanged: its existing row `Every `### Architecture` bullet` already covers the new bullet. Do not add a row and do not edit the `cli/test/` corpus test that grades the table.

**Verification:**

- `grep -n 'No task commits a workflow edit' plugin/agents/task-plan-reviewer.md` prints the new bullet, and it sits between the `### Architecture (Must Fix)` heading and the next `###` heading (`grep -n '^### ' plugin/agents/task-plan-reviewer.md` brackets it).
- `grep -n 'Workflow edits:' plugin/agents/task-plan-writer.md` resolves the label this task cites, and `grep -n 'Workflow change (applied by hand)' plugin/agents/task-plan-reviewer.md` prints the heading spelled byte-for-byte as in `plugin/agents/layer-implementer.md`.
- The bullet restates none of the writer's form beyond what grading names: no ordering rule, points value or `manual_setup` instruction is spelled in the reviewer that the writer's item does not already state.
- Applied by hand to the prompt's evidence — a task whose plan said *"`.github/workflows/checks.yml`: add four steps"* — the new bullet grades that per-task file a Must Fix.
