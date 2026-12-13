### Task 33 — Register the review-files corpus test as a tree guard

**Goal:** A later change to a reviewer's definition, its schema or the flow files runs the suite that holds them to the saving and verdict rule.

**Depends on:** Task 30, which adds `cli/test/review-files-corpus.test.mjs`. It reads `plugin/agents/`, `plugin/instructions/` and `plugin/schemas/`.

### Targets

- `devscene.config.json` — its `treeGuards` list only.

**Work:**

- [ ] Append two entries, in the file's existing formatting: `test` `test/review-files-corpus.test.mjs` with `covers` `plugin/**/*.md`, and the same `test` with `covers` `plugin/schemas/**`. The `test` value is relative to `cli/`, as the other `cli` guards spell it. Change no other key.

**Verification:**

- The file parses as JSON and `git diff -- devscene.config.json` shows the two added entries only.
- The `test` path names the file Task 30 created.
