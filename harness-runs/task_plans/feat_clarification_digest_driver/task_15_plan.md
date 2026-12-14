### Task 15 — Validate the new graph, and correct what the config and watcher documents say the driver covers

**Goal:** Add the graph to the schema gate, and make every current statement of what script-driven planning drives include the clarification digest.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/task_clarification_digest.graph.json`.
- Task 5, `records/ledger.py` → `CLARIFICATION_DIGEST_ENTRY` (`Dc`), which the watcher's entry list mirrors.
- Task 6, the watcher's entry list, which now ends `G Ds Do Dc`, and its off reason, `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics, the improvement observations and the clarification digest are all done, so none is pending`.
- Task 12, the tenth row: `task_clarification_digest`, owning `Dc`, dispatching no agent. After a passing gate round the driver writes the statistics, then the closing observations, then the digest, and the engine session starts at `D`. It starts at `Dd` when `phases.docs` is on and that entry is open, and at `G` only when the launcher answers `in-session`.

**Where this task stops.** The dated decision record is Task 16's file, `docs/flow-graph-walker.md`.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`
- `docs/watcher.md`

**Work:**

- [ ] **The schema gate.** `validate:graphscene-schema` gains one `-d` for the new graph after the improvement-observations graph, and the legs `3g` / `3h` paragraph of `docs/development.md` names it.
- [ ] **The key's description**, in `schemas/devscene.config.schema.json` and the §5 row of `docs/config.md`: add the clarification digest to what is driven by script, wherever each text lists the phases. After a passing gate round the engine session starts at Phase D's docs entry when docs are on, and at its completion check otherwise.
- [ ] **`docs/watcher.md`, when a launch is taken.** In the paragraphs opening **When a launch takes it.** and *"An environment that cannot run the driver"*, the digest entry, its constant and its row join the lists, and the off reason is quoted byte for byte.
- [ ] **`docs/watcher.md`, the sequence.** Ten rows, the new one last, with no session of its own; the hand-off as stated above. The paragraph also cites each row's heading in `docs/flow-graph-walker.md`; Task 16 writes the new row's heading and adds its citation here.

**Verification:**

- `jq -r '.scripts["validate:graphscene-schema"]' package.json` shows one `-d` for the new graph, directly after the `task_improvement_observations.graph.json` one.
- `jq empty schemas/devscene.config.schema.json` exits zero, and `git diff schemas/devscene.config.schema.json` shows only the `scriptDrivenPlanning` description changed.
- `git grep -n -e "nine rows" -e "clarification digest otherwise" -e "starts at .Dc" -e "the branch statistics and the improvement observations are all done" -- docs/watcher.md docs/config.md schemas` prints nothing.
- The off reason in `docs/watcher.md` matches the literal in `cli/templates/scripts/autonomous-watcher.sh`.
