### Task 5 — Register the new suite as a tree guard

**Goal:** Register the new suite in `devscene.config.json`, so that any later unit editing the files it reads runs it.

**Depends on:** Task 4, which creates `cli/test/direct-instruction-corpus.test.mjs`. That suite reads agent definitions under `plugin/agents/` and `plugin/instructions/finding_grades.md`.

### Targets

- `devscene.config.json`

**Work:**

- [ ] Append two entries to the end of `treeGuards`, in the shape of the existing ones. `test` is relative to `cli/`, as in every entry for a suite in that package:
  - `{ "test": "test/direct-instruction-corpus.test.mjs", "covers": "plugin/agents/*.md" }`
  - `{ "test": "test/direct-instruction-corpus.test.mjs", "covers": "plugin/instructions/finding_grades.md" }`

**Verification:**

- `devscene.config.json` still parses as JSON, and `git diff HEAD -- devscene.config.json` shows only the two added entries and the comma before them.
- `cli/` joined with the entries' `test` value names a file that exists.
- Every plugin file the suite reads is matched by one of the two `covers` globs.
