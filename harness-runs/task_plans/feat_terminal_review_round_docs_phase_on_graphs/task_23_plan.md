### Task 23 — Drop the checks the plugin's changes left behind

**Goal:** The suite on main-checkout resolution no longer speaks of a plugin file that is gone, and the citer list of `agent_return_contract.md` is held exactly again.

**Depends on:**

- Task 20, which deleted `plugin/instructions/commit_calls.md`. The suite on main-checkout resolution passes with and without the file: `inheritedRowFiles` names it only while it exists.
- Task 18, which let `checkRoster` in `cli/test/agent-return-schemas.test.mjs` accept `plugin/instructions/docs_phase_instructions.md` listed without naming the module.
- Task 22, which took that file off the list in `docs/instruction-files.md` → `` ### `plugin/instructions/agent_return_contract.md` ``. Nothing uses the allowance after that.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`
- `cli/test/agent-return-schemas.test.mjs`

**Work:**

- [ ] `main-repo-resolution-corpus.test.mjs`: remove `inheritedRowFiles`, `inWorkingTree` where nothing else uses it, and their two cases. The case `main-repo-literal-spelling` then expects the sentence in `ROW_BINDERS` alone. Update the header's sentence on an inherited row.
- [ ] `agent-return-schemas.test.mjs`: remove Task 18's allowance, its comment and its literal cases. `checkRoster` again reports every listed file that does not name the module. The case `bad samples: a roster that differs from the citing files is rejected` stays.

**Verification:**

- Both suites pass, and `git grep -n "commit_calls\|inheritedRowFiles" -- cli` finds nothing.
- `git grep -n "docs_phase_instructions" -- cli/test/agent-return-schemas.test.mjs` finds nothing.
- No import is left unused.
