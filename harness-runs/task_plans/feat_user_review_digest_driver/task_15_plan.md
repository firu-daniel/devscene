### Task 15 — Validate the new graph, and add the round's digest to the config descriptions

**Goal:** Put the round's digest graph under the schema gate every shipped graph passes, and make the configuration key's descriptions say that the run driver writes a round's clarification digest and that the engine session then takes over at the round's last entry.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/user_review_clarification_digest.graph.json`.
- Task 2, whose `cli/src/config/model.ts` doc comment carries the same two facts: the driver adds a block for each question of the branch that has none, committed with the round's `R5c` tick, or ticks `R5c` alone when there is nothing to add or, with the cause logged, when the write or commit failed; and the engine session takes over at the docs entry when that is open and at the round's last entry, `R5`, otherwise.

**Where this task stops.** The watcher, remote-execution and instruction-file documents are Task 16's, the decision record Task 17's. This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/README.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] **The gate.** `package.json` → `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/user_review_clarification_digest.graph.json` directly after the round observations graph's `-d`. `docs/development.md` → the legs `3g` / `3h` paragraph, and `schemas/README.md` → the sentence listing the harness's graphs, each gain *"the graph that adds a user-review round's clarification digest blocks `cli/templates/scripts/flows/user_review_clarification_digest.graph.json`"* directly after the round observations graph.
- [ ] **The schema's description.** In `scriptDrivenPlanning`'s `description`, after the clause ending *"or ticking R5o alone with the cause logged"*, add *"; then it adds a block to the branch's clarification digest for each question that has none, committing the file with the round's R5c tick, or ticking R5c alone when there is nothing to add or, with the cause logged, when the write or commit failed"*; and *"at its clarification digest otherwise"* becomes *"at its last entry, R5, otherwise"*. The description carries no backticks.
- [ ] **`docs/config.md` → the `execution.scriptDrivenPlanning` row**, the same two edits in the same words, the entry ids in backticks as the row spells them.

**Verification:**

- `jq empty package.json` and `jq empty schemas/devscene.config.schema.json` exit zero.
- `git grep -n "clarification digest otherwise" -- docs/config.md schemas/devscene.config.schema.json` prints nothing.
- `git grep -l "user_review_clarification_digest.graph.json" -- package.json docs/development.md schemas/README.md` prints all three files.
