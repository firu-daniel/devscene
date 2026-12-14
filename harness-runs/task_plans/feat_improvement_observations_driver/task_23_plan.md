### Task 23 — Validate the new graph, and correct what the config and watcher documents say the driver covers

**Goal:** Add the graph to the schema gate, and make every current statement of what script-driven planning drives include the improvement observations.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/task_improvement_observations.graph.json`.
- Task 14, the watcher's entry list, which now ends `G Ds Do`, and its off reason, `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics and the improvement observations are all done, so none is pending`.
- Task 20, the ninth row: `task_improvement_observations`, owning `Do`, dispatching no agent. After a passing gate round the driver writes the statistics, then the closing observations, and the engine session starts at `Dc`. It starts at `Dd` when `phases.docs` is on and that entry is open, and at `G` only when the launcher answers `in-session`.

**Where this task stops.** The dated decision record is Task 24's file, `docs/flow-graph-walker.md`.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`
- `docs/watcher.md`

**Work:**

- [ ] **The schema gate.** `validate:graphscene-schema` gains one `-d` for the new graph after the branch-statistics graph, and the legs `3g` / `3h` paragraph of `docs/development.md` names it.
- [ ] **The key's description**, in `schemas/devscene.config.schema.json` and the §5 row of `docs/config.md`: add the improvement observations to what is driven by script, wherever each text lists the phases. After a passing gate round the engine session starts at Phase D's docs entry when docs are on, and at its clarification digest otherwise.
- [ ] **`docs/watcher.md`, when a launch is taken.** In the paragraphs opening **When a launch takes it.** and *"An environment that cannot run the driver"*, the observations entry and its row join the list, and the off reason is quoted byte for byte.
- [ ] **`docs/watcher.md`, the sequence.** Nine rows, the new one last, with no session of its own; the hand-off as stated above.

**Deviations from plan:**

- **Assumption:** `docs/watcher.md`'s sequence also cites `docs/flow-graph-walker.md` → `### Phase D — the improvement observations row`, beside the other rows' headings. Task 24 creates that heading under that exact text, so the citation resolves once Task 24 lands; removing it is a one-phrase edit.

**Verification:**

- `jq -r '.scripts["validate:graphscene-schema"]' package.json` shows one `-d` for the new graph, directly after the `task_branch_statistics.graph.json` one.
- `jq empty schemas/devscene.config.schema.json` exits zero, and `git diff schemas/devscene.config.schema.json` shows only the `scriptDrivenPlanning` description changed.
- `git grep -n -e "eight rows" -e "improvement observations otherwise" -e "the Run gates phase and the branch statistics are all done" -- docs/watcher.md docs/config.md schemas` prints nothing.
- The off reason in `docs/watcher.md` matches the literal in `cli/templates/scripts/autonomous-watcher.sh`.
