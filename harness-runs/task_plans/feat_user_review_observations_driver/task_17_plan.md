### Task 17 — Validate the new graph, and add the round's observations to the config descriptions

**Goal:** Put the round's observations graph under the schema gate every shipped graph passes, and make the configuration key's description say that the run driver writes a round's closing observations and that the engine session then takes over at the round's clarification digest.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`.
- Task 2, whose `cli/src/config/model.ts` → `ExecutionConfig.scriptDrivenPlanning` doc comment carries, after the round's branch statistics, *"and then its closing improvement observations (the round's counted conditions written under the round's label and committed with the round's `R5o` tick, or `R5o` ticked alone with the cause logged)"*, and names the round's clarification digest as where the engine session takes over after them. The schema's description and `docs/config.md`'s row say the same.

**Where this task stops.** The watcher, remote-execution and instruction-file documents are Task 18's, the decision record Task 19's. This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/README.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] **The gate.** `package.json` → `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/user_review_improvement_observations.graph.json` directly after the round statistics graph's `-d`. `docs/development.md` → the legs `3g` / `3h` paragraph, and `schemas/README.md` → the sentence listing the harness's graphs, each gain *"the graph that writes a user-review round's closing improvement observations `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`"* directly after the round statistics graph.
- [ ] **The schema's description.** In `scriptDrivenPlanning`'s `description`, after *"updates the round's branch statistics, committing the file with the round's `R5s` tick, or ticking `R5s` alone with the cause logged"*, add *"; then it writes the round's closing improvement observations, counted from committed files by a script, under the round's label, committing the file with the round's `R5o` tick, or ticking `R5o` alone with the cause logged"*; and *"and at its improvement observations otherwise"* becomes *"and at its clarification digest otherwise"*.
- [ ] **`docs/config.md` → the `execution.scriptDrivenPlanning` row**, the same two edits in the same words, so the row, the schema and the model comment agree.

**Verification:**

- `git grep -n -F "user_review_improvement_observations.graph.json" -- package.json docs/development.md schemas/README.md` prints one line per file, and in `package.json` it follows the round statistics graph's `-d` on the same line.
- `jq empty schemas/devscene.config.schema.json` and `jq empty package.json` exit zero.
- `git grep -n "improvement observations otherwise" -- docs/config.md schemas/devscene.config.schema.json` prints nothing, and `git grep -n "R5o" -- docs/config.md schemas/devscene.config.schema.json` prints one line per file.
