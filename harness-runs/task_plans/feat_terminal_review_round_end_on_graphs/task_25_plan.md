### Task 25 — Hold the two corpus lists exactly again

**Goal:** The two corpus checks hold their lists and the plugin files equal with no exception.

**Depends on:**

- Task 17, which let both suites accept `plugin/instructions/clarification_digest_instructions.md` being absent.
- Task 20, which deleted that file, and Task 24, which took it off the lists in `docs/instruction-files.md`. Nothing uses the allowance after that.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`

**Work:**

- [ ] Remove both allowances, their comments, the literal cases that accept their states, and the file's rows in `untrusted-input-corpus.test.mjs`. Keep a refusing case where the suite had none like it before Task 17.

**Verification:**

- Both suites pass, and `git grep -n "clarification_digest_instructions" -- cli` finds nothing.
- No import or function is left unused.
