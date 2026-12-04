### Task 7 — Pin the workflow park point's wire literals with a corpus check

**Goal:** Add one `cli/test/` suite that fails when the workflow park point's wire literals, the task plan reviewer's citation of the writer's `**Workflow edits:**` item, the conventions reviewer's citation of the conventions writer's workflow-edit bullet, or the provenance header literal stop agreeing across the files that carry them — the static check `harness-runs/lessons.md` → `## Agent prose` (*"the same change ships the static check that holds the two aligned"*) requires once one rule is stated in several agent definitions.

**Depends on:** Tasks 1–6, whose text this suite reads. The literals and the files each must appear in, byte-for-byte:

- **`### Workflow change (applied by hand)`** — the park-point section heading (Task 1 defines it). It appears in `plugin/agents/layer-implementer.md` (Task 1), in `plugin/agents/task-plan-writer.md` inside `## Process` (the **`**Workflow edits:**`** item, Task 2) **and** inside `## Revision mode` (the sentence that keys on it, Task 2), in `plugin/agents/task-plan-reviewer.md` (the **`**No task commits a workflow edit.**`** bullet, Task 3), and in `plugin/instructions/plan_orchestration_instructions_autonomous.md` (the **`**A workflow park point.**`** paragraph, Task 4).
- **`workflow park point: `** — the blocker prefix, trailing space included (Task 1). It appears in `plugin/agents/layer-implementer.md` (Task 1) and `plugin/instructions/plan_orchestration_instructions_autonomous.md` (Task 4).
- **`**A workflow park point, in every mode.**`** — the implementer paragraph's label (Task 1). It appears in `plugin/agents/layer-implementer.md` and is cited in `plugin/agents/task-plan-writer.md` (Task 2) and `plugin/instructions/plan_orchestration_instructions_autonomous.md` (Task 4).
- **`**Workflow edits:**`** — the writer's checklist label (Task 2). It appears in `plugin/agents/task-plan-writer.md`, and the one line of `plugin/agents/task-plan-reviewer.md` that carries **`**No task commits a workflow edit.**`** (Task 3) also carries it.
- **The conventions writer's workflow-edit bullet label** (Task 5 defines it), byte-for-byte:

  ```
  **The workflow-edit rule, in the document that owns `.github/workflows/`.**
  ```

  It appears in `plugin/agents/conventions-writer.md` (the *On every dispatch* bullet of `## The document`, Task 5), and the one line of `plugin/agents/conventions-reviewer.md` that carries **`17. **The workflow-edit rule is where it is owed.**`** (check (17), Task 6) also carries it.
- **`NO UNATTENDED PUSH CHANGES A WORKFLOW FILE`** — the provenance header literal. It appears in `plugin/agents/conventions-writer.md` (the `<scripts_dir>` row exception and the bullet, Task 5), in `plugin/agents/conventions-reviewer.md` (check (3)'s second exemption, whose duty greps it, Task 6), and in `cli/templates/scripts/push-branch.sh` (the shipped header, existing and unchanged — the file the two agent definitions name as provenance).

**Where this task stops.** It adds the suite only. Its `treeGuards` entries in `devscene.config.json` are added by **Task 8** (the `general` layer owns that file), per `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 8. It edits no plugin file: a failing assertion is fixed in the plugin file the earlier task owns, never by loosening a constant here.

### Targets

- `cli/test/workflow-park-point-corpus.test.mjs` — new.

**Work:**

- [ ] Create `cli/test/workflow-park-point-corpus.test.mjs`, opening with a doc-comment header in the shape of `cli/test/must-fix-triggers-corpus.test.mjs`'s: **"The rule this suite exists to enforce"** — each literal above is spelled byte-identically in every file that carries it, and each cited label sits on the citing line; a line that it is registered as a tree guard by Task 8's `general` change to `devscene.config.json`; and a **"Not covered, deliberately"** list (whether a file's prose around a literal is correct; the docs under `docs/`, which name the behaviour in adopter terms rather than these literals; `scripts/push-branch.sh`, this repository's self-adopted copy, which `init` writes from the template; a literal added to a further file).
- [ ] Declare each literal once, as a top-level constant, and each read path once (the six plugin files and `cli/templates/scripts/push-branch.sh`), joined from `WORKSPACE_ROOT` (`cli/test/helpers/fixture.mjs`); read each file with `readFileSync`. Use `node:test` and `node:assert/strict`, as every suite in `cli/test/` does.
- [ ] One `test(...)` per literal, asserting it is a substring of every file the **Depends on:** list names for it, each assertion's message naming the file and the literal. For the section heading in `plugin/agents/task-plan-writer.md`, slice the file at its `## Process` and `## Revision mode` headings and assert the heading inside each slice; a missing heading fails with a message naming it, never a thrown `undefined`.
- [ ] One `test(...)` for the reviewer's citation: find the line of `plugin/agents/task-plan-reviewer.md` that contains `**No task commits a workflow edit.**`, assert exactly one such line exists, and assert it also contains `**Workflow edits:**`; assert `plugin/agents/task-plan-writer.md` contains `**Workflow edits:**`.
- [ ] Two `test(...)`s for the conventions pair, each assertion's message naming the file and the literal: (1) find the line of `plugin/agents/conventions-reviewer.md` that contains `17. **The workflow-edit rule is where it is owed.**`, assert exactly one such line exists, and assert it also contains the writer's bullet label; assert `plugin/agents/conventions-writer.md` contains that label. (2) Assert `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` is a substring of `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `cli/templates/scripts/push-branch.sh`.

**Verification:**

- Run this task's own new suite: `npm test --workspace cli -- test/workflow-park-point-corpus.test.mjs`, from the repository root, as one plain foreground command (`.claude/context/conventions.md` → `## The testing bar`); every test passes against Tasks 1–6's text and the shipped `cli/templates/scripts/push-branch.sh`.
- Each literal is spelled once in the suite: `grep -c 'Workflow change (applied by hand)' cli/test/workflow-park-point-corpus.test.mjs` and `grep -c 'workflow park point: ' cli/test/workflow-park-point-corpus.test.mjs` each print a count whose only code hit is the constant's declaration (any other hit is in the header comment); the same holds for `grep -c 'NO UNATTENDED PUSH CHANGES A WORKFLOW FILE'` and `grep -c 'in the document that owns'` on the suite.
- Read the suite against the **Depends on:** list: every (literal, file) pair there is asserted, and no assertion names a file outside it — so a rewording of either literal in any one carrying file fails the suite.
- `git diff --stat` lists `cli/test/workflow-park-point-corpus.test.mjs` and no plugin or template file.
