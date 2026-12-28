### Task 16 — Let the main-checkout check admit the cut observations module

**Goal:** The check of who resolves the main checkout passes before and after Task 19 takes the `<MAIN_REPO>` row out of `plugin/instructions/improvement_observations_instructions.md`, and before and after Task 23 corrects the list.

**What is there.** `cli/test/main-repo-resolution-corpus.test.mjs` holds two sets equal: the plugin files that carry the resolution clause, and the list in `docs/instruction-files.md` → `` ### `plugin/instructions/main_repo_resolution.md` ``. Several cases derive their expected set from that list (`ROSTER`, `ROW_BINDERS`). The module is in both today. Three later commits change that:

- Task 19 removes the module's commit call, the only user of its `<MAIN_REPO>` row, and so the row. The list still names the file.
- Task 23 takes the file off the list.
- Task 24 removes the allowance this task adds.

**Where this task stops.** It edits no plugin file and no document.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`

**Work:**

- [ ] The expected sets leave out `plugin/instructions/improvement_observations_instructions.md` while the list names it and the file does not carry the clause. That is the only state newly accepted: the file carrying the clause without being listed is still a problem, and every other file stays exact in both directions.
- [ ] Put the derivation in one function over a list and the files' texts, so that it can be called with inline text. One comment at the allowance says that Task 19 of `feat_terminal_review_round_statistics_and_observations_on_graphs` needs it and Task 24 removes it.
- [ ] Literal cases over inline text. Accepted: listed and carrying; listed and not carrying; neither. Refused: carrying and not listed; a second file listed and not carrying.

**Verification:**

- The suite passes on the tree this task leaves, where the module still has its row.
- The accepted cases are the states after this task, after Task 19 and after Task 23.
