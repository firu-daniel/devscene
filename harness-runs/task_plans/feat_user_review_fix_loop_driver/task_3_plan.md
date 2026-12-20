### Task 3 — Hold the assumption line aligned with the layer reviewer

**Goal:** Extend the suite that keeps the assumption line the same in its writer and its readers, so it also covers `layer-reviewer`.

**Depends on:** Task 2, which makes `plugin/agents/layer-reviewer.md` judge each line opening `` `**Assumption:** ` `` in its `## Process` step 1.

`cli/test/assumption-line-corpus.test.mjs` reads a fixed list of files, so it is no tree guard and needs no `treeGuards` entry. It already checks that `layer-implementer` writes the literal and that both branch reviewers read it with one identical sentence. `layer-reviewer` reads the same literal in one detail file rather than by a grep over a folder, so it does not carry that sentence.

### Targets

- `cli/test/assumption-line-corpus.test.mjs`

**Work:**

- [ ] Add a case asserting that `plugin/agents/layer-reviewer.md` holds the literal `**Assumption:** ` inside its `## Process` section.
- [ ] Update the file's header: the rule it enforces now names the layer reviewer, and it reads five tracked files.

**Verification:**

- `npm test --workspace cli -- test/assumption-line-corpus.test.mjs` passes.
- The new case takes the section's text from its heading to the next `## ` line, so the literal elsewhere in the file would not satisfy it.
