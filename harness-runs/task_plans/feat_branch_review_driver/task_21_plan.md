### Task 21 — Validate the new graph and restate `execution.scriptDrivenPlanning`

**Goal:** Gate 3's leg `3g` validates `cli/templates/scripts/flows/task_branch_review.graph.json` against GraphScene's format-6 schema, as it validates the other shipped graphs. The configuration key's two prose statements say the driver now also covers the branch review and its fixes, Phases B and C.

**Depends on:**
- Task 1, which ships `cli/templates/scripts/flows/task_branch_review.graph.json`.
- Task 5, which restated the key's condensed one-line copy in `cli/src/config/model.ts` as *"drives the task engine's planning, Phase A, the implemented-branch reviews (Phases A1.5 and A2) and the branch review and its fixes (Phases B and C) by script …"*. The schema description and the `docs/config.md` row say the same in their own full sentences. `.claude/context/conventions.md` → `### The order files are created …` item 1 makes the schema, the model, the check and `docs/config.md` §5 one contract in four places. `cli/src/config/check.ts` reads no description and needs no change.

**Where this task stops.** It edits catch-all-layer files only, at the repository root. Rule for both description edits: the key's name, type and default are unchanged. Only the description of what `true` drives grows.

### Targets

- `package.json` → `validate:graphscene-schema`
- `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description`
- `docs/config.md` → §5, the `execution.scriptDrivenPlanning` row
- `docs/development.md` → `## 5. Verifying a change`, the paragraph on legs `3g` and `3h`

**Work:**

- [ ] `package.json`: in `validate:graphscene-schema`, add `-d cli/templates/scripts/flows/task_branch_review.graph.json` after the `task_architecture_review.graph.json` argument. Change nothing else in the script.
- [ ] `schemas/devscene.config.schema.json`: in the description, *"drives the task engine's planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2)"* gains *"and the branch review and its fixes (Phases B and C)"*. Where the description names the graphs the driver walks, add `task_branch_review`. Where it says where the engine session takes over, that is now Phase C2.
- [ ] `docs/config.md` §5: the same change to the row's description cell, in that table's wording.
- [ ] `docs/development.md`: the legs `3g` / `3h` paragraph's list of graphs `3g` validates gains `task_branch_review.graph.json`.
  - **Deviations from plan:** Both descriptions also carry a closing *"Applies to the task engine's planning, Phase A and the implemented-branch reviews; every other phase … is unchanged"* sentence, which would have contradicted the widened opening clause; it gained *"and the branch review and its fixes"* in both files. Neither description names the graphs the driver walks, so no `task_branch_review` name was added there.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_branch_review.graph.json` exits 0.
- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json` exits 0 — the schema is still valid JSON Schema and this repository's configuration still validates.
- `grep -n "Phases B and C" schemas/devscene.config.schema.json docs/config.md` finds both descriptions.
