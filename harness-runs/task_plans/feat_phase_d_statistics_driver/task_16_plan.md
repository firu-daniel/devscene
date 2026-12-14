### Task 16 — Validate the new graph, and correct what the config and watcher documents say the driver covers

**Goal:** Add the graph to the schema gate, and make every current statement of what script-driven planning drives include the branch statistics.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/task_branch_statistics.graph.json`.
- Task 8, the watcher's entry list `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds` and its off reason, `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase and the branch statistics are all done, so none is pending`.
- Task 13, the eighth row: `task_branch_statistics`, owning `Ds`. After a passing gate round the driver writes the statistics and hands off at `Do`. It hands off at `Dd` when `phases.docs` is on and that entry is open, and at `G` only when the launcher answers `in-session`.

**Where this task stops.** The dated decision record is Task 17's file, `docs/flow-graph-walker.md`.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`
- `docs/watcher.md`

**Work:**

- [ ] **The schema gate.** `validate:graphscene-schema` gains one `-d` for the new graph after the Run gates graph, and the legs `3g` / `3h` paragraph of `docs/development.md` names it.
- [ ] **The key's description**, in `schemas/devscene.config.schema.json` and the §5 row of `docs/config.md`: add the branch statistics to what is driven by script, in both places each text lists the phases. The engine session now starts, after a passing gate round, at Phase D's docs entry when docs are on and at its improvement observations otherwise.
- [ ] **`docs/watcher.md`, when a launch is taken.** The paragraphs opening **When a launch takes it.** and *"An environment that cannot run the driver"*: the statistics entry joins the entries that take the driver, and the off reason is quoted byte for byte.
- [ ] **`docs/watcher.md`, the sequence.** In **The sequence: the driver, then the engine session, in one launch subshell.**: eight rows, the new one after the Run gates row with its one writer session, and the hand-off as stated above.
**Verification:**

- `jq -r '.scripts["validate:graphscene-schema"]' package.json` shows one `-d cli/templates/scripts/flows/task_branch_statistics.graph.json`, directly after the `task_run_gates.graph.json` one.
- `jq empty schemas/devscene.config.schema.json` exits zero, and `git diff schemas/devscene.config.schema.json` shows only the `scriptDrivenPlanning` description changed. The schema validation itself is gate legs `3a`, `3b` and `3g`, left to the Run gates phase.
- `git grep -n -e "the skeptic review and the Run gates phase are all done" -e "seven rows" -- docs/watcher.md docs/config.md schemas` prints nothing.
- The off reason in `docs/watcher.md` matches the literal in `cli/templates/scripts/autonomous-watcher.sh`.
