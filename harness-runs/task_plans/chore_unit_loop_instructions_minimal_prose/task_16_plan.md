### Task 16 — Update two tests that name text the plugin files no longer carry

**Goal:** `cli/test/review-files-corpus.test.mjs` lets `agent_return_contract.md` name `review_files.md` without citing it, because its citer list did. Task 5 removed that list, so the allowance has nothing left to allow. A comment in `cli/test/flow-walker-resume.test.mjs` quotes a sentence of the ledger document that Task 13 was free to reword.

**Depends on:** Task 5, which emptied `plugin/instructions/agent_return_contract.md` → `## Who may cite this`, and Task 13, which kept only the label **Idempotency:** fixed in `plugin/instructions/autonomous_pause_and_ledger.md` §1.6.

**Where this task stops.** The roster in `plugin/instructions/review_files.md` stays in that file, so the test goes on reading it there. In `flow-walker-resume.test.mjs`, only the comment changes.

### Targets

- `cli/test/review-files-corpus.test.mjs`
- `cli/test/flow-walker-resume.test.mjs`

**Work:**

- [ ] Remove `'plugin/instructions/agent_return_contract.md'` from `NAMERS_OFF_ROSTER`, and correct the comment above it: one roster lists the file now, not two.
- [ ] In `flow-walker-resume.test.mjs`, replace the comment that opens `// §1.6: "**Idempotency:**` with `// §1.6 → **Idempotency**: the second commit finds nothing staged.`

**Verification:**

- `npm test --workspace cli -- test/review-files-corpus.test.mjs` passes.
- `npm test --workspace cli -- test/flow-walker-resume.test.mjs` passes.
- `git grep -n -F -e 'review_files.md' -- plugin/instructions/agent_return_contract.md` prints nothing.
- `git diff HEAD -- cli/test/flow-walker-resume.test.mjs` changes one comment line and no code.
