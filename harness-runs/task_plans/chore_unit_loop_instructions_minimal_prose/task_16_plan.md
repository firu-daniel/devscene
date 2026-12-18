### Task 16 — Drop the review-files test's allowance for the removed roster

**Goal:** `cli/test/review-files-corpus.test.mjs` lets `agent_return_contract.md` name `review_files.md` without citing it, because its citer list did. Task 5 removed that list, so the allowance has nothing left to allow.

**Depends on:** Task 5, which emptied `plugin/instructions/agent_return_contract.md` → `## Who may cite this`.

**Where this task stops.** The roster in `plugin/instructions/review_files.md` stays in that file, so the test goes on reading it there.

### Targets

- `cli/test/review-files-corpus.test.mjs`

**Work:**

- [ ] Remove `'plugin/instructions/agent_return_contract.md'` from `NAMERS_OFF_ROSTER`, and correct the comment above it: one roster lists the file now, not two.

**Verification:**

- `npm test --workspace cli -- test/review-files-corpus.test.mjs` passes.
- `git grep -n -F -e 'review_files.md' -- plugin/instructions/agent_return_contract.md` prints nothing.
