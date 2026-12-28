### Task 24 — Hold the main-checkout list exactly again

**Goal:** The check of who resolves the main checkout holds the list and the plugin files equal with no exception.

**Depends on:**

- Task 16, which let `cli/test/main-repo-resolution-corpus.test.mjs` accept `plugin/instructions/improvement_observations_instructions.md` on the list without the clause in the file.
- Task 19, which removed the clause from that file, and Task 23, which took the file off the list in `docs/instruction-files.md` → `` ### `plugin/instructions/main_repo_resolution.md` ``. Nothing uses the allowance after that.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`

**Work:**

- [ ] Remove the allowance, its comment and the literal cases that accept its state. Keep the cases that refuse a file on one side alone, where the suite had none before Task 16.
- [ ] In the header, correct a dated note only where it names something that is gone as if it still stood, the `Override D` push among them; the date and what was observed stay.

**Verification:**

- The suite passes, and `git grep -n "improvement_observations_instructions" -- cli/test/main-repo-resolution-corpus.test.mjs` finds nothing.
- No import or function is left unused.
