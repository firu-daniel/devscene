### Task 2 — Plan every root workflow change as a workflow park point

**Goal:** Make `task-plan-writer` plan any change to a file under the repository root's `.github/workflows/` as a **workflow park point** — its own readiness entry whose per-task file states the exact change and changes no file — so no task's commit carries a workflow edit, while the tasks before it commit everything else.

**Depends on:** Task 1, which adds to `plugin/agents/layer-implementer.md` the paragraph **`**A workflow park point, in every mode.**`** and defines the section heading **`### Workflow change (applied by hand)`**: a unit whose detail file carries that section is a park point, its implementer writes nothing, reads `HEAD`'s copy of every path the section names, and returns `implemented` when the stated change is present or the one-line `blocker` `workflow park point: <detail file> → ### Workflow change (applied by hand) is not on the branch tip` when it is not. This task writes plans in that form and cites that paragraph; it restates neither the comparison nor the outcomes.

**Source:** `plugin/agents/task-plan-writer.md` → `## Process` step 5 (the plan-risk checklist) and `## Revision mode`.

**Where this task stops.** The reviewer's grading of the form is **Task 3**; the question the autonomous flow writes from the blocker is **Task 4**. This task is the one statement of the plan form: Task 3 cites the bullet this task adds by its label rather than restating it.

### Targets

- `plugin/agents/task-plan-writer.md` — one new checklist item in step 5, one clause in step 7(a)'s `## Context` bullet, and one sentence in `## Revision mode`.

**Work:**

- [ ] In `## Process` step 5, add a checklist item labelled **`**Workflow edits:**`** immediately after the **Conventions-document prohibition** item, stating as direct instructions: no task's `### Targets` or `**Work:**` names a file under the repository root's `.github/workflows/` (a `workflows/` directory anywhere else is an ordinary path); such a change is planned as a **workflow park point** — its own readiness entry, `_(layer: …)_` the layer whose `path` is the longest of `.github/workflows`, `.github` and `"."` in `<layer_path_map>`, `_(points: 5)_`, ordered after every task whose committed work the change needs on the branch and before every task that needs the change; a capability that touches a workflow file **among** other targets is split, its other targets keeping their task.
- [ ] In the same item, the park point's per-task file form: a `### Workflow change (applied by hand)` section naming, per file, its repo-relative path and the exact change — the whole content of a created file, a unified diff of an edited one, or `deleted` — complete enough for the owner to apply it from the section alone; `### Targets` reading `none — this task changes no file`; one `**Work:**` bullet citing `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.** rather than stating an outcome itself; and a `**Verification:**` bullet that the stated change is on the branch tip.
- [ ] In the same item, the human step: each park point is one `manual_setup` entry naming it — the owner applies the change and pushes it by hand in a supervised session — and so appears in the story index's `## Context` `Manual setup required:` list.
- [ ] In step 7(a)'s `## Context` bullet, no wording change is needed beyond what the item above already routes through `manual_setup`; confirm the `Manual setup required:` clause there still reads correctly with park points among its entries, and edit it only if it would exclude them (it names "human-performed infrastructure steps").
- [ ] In `## Revision mode`, add one sentence: a revision dispatch carrying an answered question raised by a workflow park point changes no plan file — the park point's task re-checks the branch tip when the run resumes, so the answer is never applied as a plan change.

**Verification:**

- `grep -n 'Workflow edits:' plugin/agents/task-plan-writer.md` prints the new item inside `## Process` step 5, and `grep -n 'Workflow change (applied by hand)' plugin/agents/task-plan-writer.md` prints the section heading spelled byte-for-byte as Task 1 defines it.
- `grep -n 'A workflow park point, in every mode' plugin/agents/task-plan-writer.md` prints the citation, and the same label resolves in `plugin/agents/layer-implementer.md` (Task 1).
- The new item carries no Must Fix grading phrase (`grep -n 'Must Fix' plugin/agents/task-plan-writer.md` shows no new hit), so the `### Must Fix triggers` corpus that grades agent definitions needs no exemption for it.
- `git diff -- plugin/schemas/task-plan-writer.return.json` is empty: `manual_setup` already carries the park point's entry, and no return field is added or renamed.
- Write a two-task scratch plan in your head against the new item — one task editing `cli/x.ts` and `.github/workflows/ci.yml` together — and confirm the item, read alone, splits it into the `cli` task and a park point with the `### Workflow change (applied by hand)` section, ordered after it.
