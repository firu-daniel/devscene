### Task 17 — Validate the new graph, and add the round's statistics to the config descriptions

**Goal:** Put the new graph under the schema gate, and make every current statement of what script-driven planning drives on a round include its branch statistics, with the engine session's new starting point.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/user_review_branch_statistics.graph.json`.
- Task 13, the user-review table's fifth row, `user_review_branch_statistics`, owning `R5s`. After a round's passing gate round, the driver updates the branch statistics: it commits them with `R5s` ticked, or ticks `R5s` alone with the cause logged, never parking. It then hands off at the improvement-observations entry `R5o`. While the docs entry `R5d` is open, as it is with `phases.docs` on, it hands off at `R5d` before any statistics. At `RG` it hands off only when the gate launcher answers `in-session`.

**Where this task stops.** `ExecutionConfig.scriptDrivenPlanning`'s doc comment is Task 3's. The watcher and instruction-file documents are Task 18's, and the dated decision record is Task 19's.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`
- `schemas/README.md`

**Work:**

- [ ] **The schema gate.** `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/user_review_branch_statistics.graph.json` directly after the `user_review_run_gates.graph.json` one, and the legs `3g` / `3h` paragraph of `docs/development.md` names the new graph in its list.
- [ ] **The key's description**, in `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` and in the §5 row of `docs/config.md`, in each place either text lists a round's driven phases. After the round's Run gates and test fixes, add its branch statistics: the file updated and committed with the round's `R5s` tick, or `R5s` ticked alone with the cause logged. The engine session then takes over at the round's docs entry when that is open, and at its improvement observations otherwise.
- [ ] **`schemas/README.md`.** The sentence listing the harness's graphs gains `cli/templates/scripts/flows/user_review_branch_statistics.graph.json`, the graph that updates a user-review round's branch statistics, after the round Run gates graph.

**Verification:**

- `jq -r '.scripts["validate:graphscene-schema"]' package.json` shows one `-d cli/templates/scripts/flows/user_review_branch_statistics.graph.json`, directly after the `user_review_run_gates.graph.json` one.
- `jq empty schemas/devscene.config.schema.json` exits zero, and `git diff schemas/devscene.config.schema.json` shows only `scriptDrivenPlanning`'s description changed. The schema validation itself is gate legs `3a`, `3b` and `3g`, left to the Run gates phase.
- The `docs/config.md` row and the schema description name the same round steps in the same order.

**Deviations from plan:**

- The key's description says the driver updates the round's branch statistics after a passing gate round *unless the round's docs entry is open*: Task 13's driver hands off at `R5d` before any statistics while that entry is open, so a description saying the statistics always follow the gates would be wrong for a `phases.docs` round.
- Schema validation (gate legs `3a`, `3b`, `3g`) was not run here: deferred to the Run gates phase, which runs `commands.test`. This unit ran `jq empty schemas/devscene.config.schema.json` (exit 0) and `jq -r '.scripts["validate:graphscene-schema"]' package.json` (one `user_review_branch_statistics.graph.json` entry, directly after `user_review_run_gates.graph.json`).
