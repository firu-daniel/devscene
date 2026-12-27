### Task 20 — Drop the check on the removed commit module

**Goal:** The suite on main-checkout resolution no longer speaks of a plugin file that is gone.

**Depends on:** Task 19, which deleted `plugin/instructions/commit_calls.md`. The suite passes with and without the file: `inheritedRowFiles` names it only while it exists.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`

**Work:**

- [ ] Remove `inheritedRowFiles`, `inWorkingTree` where nothing else uses it, and their two cases. The case `main-repo-literal-spelling` then expects the sentence in `ROW_BINDERS` alone. Update the header's sentence on an inherited row.

**Verification:**

- The suite passes, and `git grep -n "commit_calls\|inheritedRowFiles" -- cli` finds nothing.
- No import is left unused.
