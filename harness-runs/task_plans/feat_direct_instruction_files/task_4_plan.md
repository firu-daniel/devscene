### Task 4 — Add the static check that holds the shared wording and grade aligned

**Goal:** Add one suite that fails when the definitions stop agreeing on which files the rule covers, what may stay in them, or how the finding is graded.

**Depends on:** Tasks 1, 2 and 3, which write the text this suite reads. The exact strings are:

- **Covered files:** `agent, command or instruction file`
- **What may stay:** `what its reader must do, the facts it needs to do that, and every edge case`
- **The files that carry both strings together, on exactly one line each:** `plugin/agents/task-plan-writer.md`, `plugin/agents/task-plan-reviewer.md`, `plugin/agents/layer-implementer.md`, `plugin/agents/branch-reviewer.md`, `plugin/agents/layer-reviewer.md`, `plugin/agents/skeptic-reviewer.md` and `plugin/instructions/finding_grades.md`
- **The shared paragraph:** the line opening `**Prose volume — the receiving side.**`, byte-identical in `branch-reviewer.md`, `layer-reviewer.md` and `skeptic-reviewer.md`
- **The triggers row in those three:** `| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |`
- **The triggers row in `task-plan-reviewer.md`:** `| **No text without a reader** | Wrong build |`

**Where this task stops.** The suite reads several files as text, so it needs `treeGuards` entries in `devscene.config.json`. **Task 5 adds them.** This task edits no plugin file: a mismatch between the strings above and the tree is reported, not fixed here.

### Targets

- `cli/test/direct-instruction-corpus.test.mjs` (new)

**Work:**

- [ ] Open the file with a header stating *"The rule this suite exists to enforce"*, that it is registered as a tree guard in `devscene.config.json`, and what it deliberately does not cover: whether other text in a plugin file meets the rule, which only a reviewer can judge. Follow `cli/test/assumption-line-corpus.test.mjs` for layout, with `node:test`, `node:assert/strict` and `WORKSPACE_ROOT` from `./helpers/fixture.mjs`.
- [ ] Assert that each of the seven files has exactly one line carrying the "what may stay" string, and that this line also carries the "covered files" string. The failure message names the file.
- [ ] Assert that the three shared paragraphs exist once per file, are byte-identical, and grade the addition `**Must Fix**`.
- [ ] Assert that each triggers row above is a whole line inside its file's `### Must Fix triggers` section.
- [ ] Add one drift case per assertion: edit the text in memory, replacing a string asserted to occur exactly once, and assert that the check throws. Write nothing to disk.

**Verification:**

- `npm test --workspace cli -- test/direct-instruction-corpus.test.mjs`, run from the repository root, exits zero with every case passing.
- Every drift case fails for the reason its title names, shown by the assertion message it matches.
- The suite creates no file inside the checkout.
