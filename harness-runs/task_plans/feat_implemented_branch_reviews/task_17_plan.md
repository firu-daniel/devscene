### Task 17 — Validate the new graphs and restate `execution.scriptDrivenPlanning`

**Goal:** Gate leg `3g` validates the two new graphs against the format-6 schema with the other three, and the configuration key's two descriptions say what the switch now covers: planning, Phase A and the implemented-branch reviews, Phases A1.5 and A2.

**Depends on:** Task 1 (`cli/templates/scripts/flows/task_parity_review.graph.json`, `cli/templates/scripts/flows/task_architecture_review.graph.json`) and Task 15 (the driver's task table runs both rows after Phase A, then hands off at the next open entry).

**How this task's implementer reads the conventions.** This is the catch-all `general` layer (`layers[]` row with `path` `"."`): read `.claude/context/conventions.md` and the documents of the layers it describes. A configuration key's description lives in four places — `schemas/devscene.config.schema.json`, `cli/src/config/model.ts`, `cli/src/config/check.ts`, `docs/config.md` §5 (`.claude/context/conventions.md` → `### The order files are created…`). This task owns the schema's description and the §5 row. The condensed one-line copy in `cli/src/config/model.ts` → the `scriptDrivenPlanning` field's doc comment is Task 2's (layer `cli`), which changes it to the same phrase, *"drives the task engine's planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2) by script"*; this task does not edit `cli/`. `cli/src/config/check.ts` carries no scope sentence.

### Targets

- `package.json` → `validate:graphscene-schema`
- `docs/development.md` → `## 5. Verifying a change`, the paragraph on legs `3g` and `3h`
- `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description`
- `docs/config.md` → §5, the `execution.scriptDrivenPlanning` row

**Work:**

- [ ] `package.json`: `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/task_parity_review.graph.json -d cli/templates/scripts/flows/task_architecture_review.graph.json` after the `task_implementation.graph.json` argument.
- [ ] `docs/development.md`: the `3g` sentence names the parity-review and architecture-review graphs beside the planning, setup and implementation graphs.
- [ ] The schema description and the §5 row: *"drives the task engine's planning and Phase A by script"* becomes *"drives the task engine's planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2) by script"*, and any later clause naming where the engine session takes over says it does so at the next open ledger entry, Phase B on a run whose reviews resolved. Change nothing else in either sentence.
  - **Deviations from plan:** Both descriptions also carry a scope sentence, *"Applies to the task engine's planning and Phase A; every other phase … is unchanged"*, that would have contradicted the restated first sentence by placing Phases A1.5 and A2 among the unchanged phases. In both files it now reads *"Applies to the task engine's planning, Phase A and the implemented-branch reviews; …"*. The rest of that sentence is unchanged.
  - **Assumption:** The §5 row's *"one headless session per planning node and per Phase A unit"* and the schema's matching clause are left as they were, because the plan says to change nothing else. This can be reversed with a one-clause edit in each file.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_parity_review.graph.json -d cli/templates/scripts/flows/task_architecture_review.graph.json` exits 0.
- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json` exits 0 — the schema still parses and accepts this repository's configuration.
- The schema description, the §5 row and `cli/src/config/model.ts`'s field comment (Task 2) state the same scope: `git grep -n -F "planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2)" -- schemas/devscene.config.schema.json docs/config.md cli/src/config/model.ts` prints a line in each of the three files.
