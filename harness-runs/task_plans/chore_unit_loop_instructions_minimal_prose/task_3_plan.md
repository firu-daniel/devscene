### Task 3 — Read the two tested citer rosters from `docs/instruction-files.md`

**Goal:** Two corpus tests parse the list under `## Who may cite this` in two plugin instruction files. That list is a maintainer note and Task 5 removes it. Make both tests read the same list from its new home, with the checks unchanged.

**Depends on:** Task 1, which creates `docs/instruction-files.md`. Under `## 1. Who cites each shared module` it has one section per module, headed exactly by the module's path in backticks (``### `plugin/instructions/agent_return_contract.md` ``, ``### `plugin/instructions/main_repo_resolution.md` ``), with one ``- `plugin/<path>` `` line per plugin citer. Entries outside the plugin start with another path and are not plugin citers. Task 1 also registers both tests for that document in `treeGuards`.

**Where this task stops.** It edits no plugin file. The old lists are still in the plugin files when this task lands, and neither test may read them afterwards. `cli/test/review-files-corpus.test.mjs` is Task 16's. The rosters in `untrusted_input.md` and `review_files.md` stay where they are, so their tests do not change.

### Targets

- `cli/test/agent-return-schemas.test.mjs`
- `cli/test/main-repo-resolution-corpus.test.mjs`

**Work:**

- [ ] `agent-return-schemas.test.mjs`: make `roster` read the module's section of the new document and match ``- `plugin/…` `` lines. Pass the document's text to `checkRoster` at every call, the two bad-sample calls included. Keep `MODULE` for the filter that leaves the module itself out. Fail with a message naming the document and the section when the section is missing.
- [ ] `main-repo-resolution-corpus.test.mjs`: make `readRoster` read that module's section of the new document, up to the next heading of the same or a higher level, and take only `plugin/` entries. The test that asserts `## Who may cite this` exists in the module asserts instead that the document has the section. Keep the assertion that the module has exactly one `## The fallback`.
- [ ] Update both header comments, the test names and the doc comments that say where the list lives. Leave the dated `RED ONCE` records as they are: they describe what was done on that date.

**Verification:**

- `npm test --workspace cli -- test/agent-return-schemas.test.mjs` passes.
- `npm test --workspace cli -- test/main-repo-resolution-corpus.test.mjs` passes.
- Each test still fails on a roster that misses a citer: the existing bad samples cover the first. For the second, `assert.deepEqual(ROSTER, carriers)` still compares the document's list with the files in the tree.
