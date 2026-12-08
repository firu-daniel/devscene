### Task 16 — Validate the new graph and restate `execution.scriptDrivenPlanning`

**Goal:** Gate 3's leg `3g` validates `cli/templates/scripts/flows/task_skeptic_review.graph.json` against GraphScene's format-6 schema, as it validates the other shipped graphs, and the configuration key's two prose statements say the driver now also covers the skeptic review and its fixes, Phase C2.

**Depends on:**
- Task 1, which ships `cli/templates/scripts/flows/task_skeptic_review.graph.json`.
- Task 5, which restated the key's condensed one-line copy in `cli/src/config/model.ts` as *"… the branch review and its fixes (Phases B and C) and the skeptic review and its fixes (Phase C2) by script …"*. The schema description and the `docs/config.md` row say the same in their own full sentences: `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` item 1 makes the schema, the model, the check and `docs/config.md` §5 one contract in four places. `cli/src/config/check.ts` reads no description and needs no change.

**Where this task stops.** Catch-all-layer files at the repository root. The key's name, type and default are unchanged; only the description of what `true` drives grows. These belong to other tasks; do not edit their files: `docs/flow-graph-walker.md` and `docs/watcher.md` (Task 17).

### Targets

- `package.json` → `validate:graphscene-schema`
- `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description`
- `docs/config.md` → §5, the `execution.scriptDrivenPlanning` row
- `docs/development.md` → `## 5. Verifying a change`, the paragraph on legs `3g` and `3h`

**Work:**

- [ ] `package.json`: in `validate:graphscene-schema`, add `-d cli/templates/scripts/flows/task_skeptic_review.graph.json` after the `task_branch_review.graph.json` argument. Change nothing else in the script.
- [ ] `schemas/devscene.config.schema.json`: in the description, *"… and the branch review and its fixes (Phases B and C)"* becomes *"…, the branch review and its fixes (Phases B and C) and the skeptic review and its fixes (Phase C2)"*; where it says where the engine session takes over (*"Phase C2 on a run whose reviews resolved"*), that is now Phase E, or Phase G where QA is off; and the closing *"Applies to …"* sentence gains the skeptic review too, so it does not contradict the opening.
- [ ] `docs/config.md` §5: the same three changes to the row's description cell, in that table's wording.
- [ ] `docs/development.md`: the legs `3g` / `3h` paragraph's list of graphs `3g` validates gains the skeptic-review graph `cli/templates/scripts/flows/task_skeptic_review.graph.json` after the branch-review graph.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_skeptic_review.graph.json` exits 0.
- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json` exits 0.
- `grep -n "Phase C2" schemas/devscene.config.schema.json docs/config.md` finds both descriptions, and neither still says the engine session takes over at Phase C2.
