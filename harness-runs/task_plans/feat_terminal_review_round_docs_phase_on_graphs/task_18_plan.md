### Task 18 — Let the return-contract check admit the cut docs instructions

**Goal:** The check of who cites `agent_return_contract.md` passes before and after Task 19 cuts `plugin/instructions/docs_phase_instructions.md`, and before and after Task 22 corrects the list.

**What is there.** `checkRoster(rosterDocText, files)` in `cli/test/agent-return-schemas.test.mjs` holds two sets equal: the plugin files that name `agent_return_contract.md`, and the list in `docs/instruction-files.md` → `` ### `plugin/instructions/agent_return_contract.md` ``. `docs_phase_instructions.md` is in both today. Three later commits change that:

- Task 19 removes the file's only mentions of the module. The list still names the file.
- Task 22 takes the file off the list.
- Task 23 removes the allowance this task adds.

**Where this task stops.** It edits no plugin file and no document.

### Targets

- `cli/test/agent-return-schemas.test.mjs`

**Work:**

- [ ] `checkRoster` accepts `plugin/instructions/docs_phase_instructions.md` on the list without the file naming the module. That is the only state it newly accepts: the same file naming the module without being listed is still a problem, and every other file stays exact in both directions.
- [ ] One comment at the allowance says that Task 19 of `feat_terminal_review_round_docs_phase_on_graphs` needs it and Task 23 removes it.
- [ ] Literal cases, with the list and the files held as inline text:
  - accepted: the file listed and naming the module; listed and not naming it; neither listed nor naming it.
  - refused: the file naming the module and not listed; a second file listed and not naming it, also while `docs_phase_instructions.md` is in the allowed state.

**Verification:**

- The suite passes on the tree this task leaves, where the plugin file still has its loop.
- The accepted cases are the states after this task, after Task 19 and after Task 22.
- The case `bad samples: a roster that differs from the citing files is rejected` is unchanged and passes.
