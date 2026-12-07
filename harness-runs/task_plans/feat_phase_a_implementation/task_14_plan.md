### Task 14 — Restate `execution.scriptDrivenPlanning` and validate the new graph

**Goal:** The configuration key's schema description and its `docs/config.md` row say what the switch now covers — the task engine's planning **and Phase A** — and gate 3g's schema validation covers the new graph.

**Depends on:**
- Task 1, which ships `cli/templates/scripts/flows/task_implementation.graph.json`.
- Task 2, which restated the key's `cli/src/config/model.ts` doc comment as *"drives the task engine's planning and Phase A by script rather than by the orchestrator"*. The key is one contract in four places (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1): the schema and `docs/config.md` §5 are this task's, the model is Task 2's, and `cli/src/config/check.ts` is unchanged because the key's name and type are.
- Tasks 10 and 12, which make the run driver walk the `task_implementation` row after planning and hand the engine session off at the next open ledger entry.

**Where this task stops.** The developer narrative in `docs/flow-graph-walker.md` and `docs/watcher.md` is Task 15's. The key keeps its name: no rename, no alias.

### Targets

- `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description`
- `docs/config.md` → §5, the `execution.scriptDrivenPlanning` row
- `package.json` → `validate:graphscene-schema`
- `docs/development.md` → `## 5. Verifying a change`, **Gate 3**, the sentence naming the graphs leg `3g` validates

**Work:**

- [ ] Schema description: replace *"then one headless session per planning node … then the engine session for the rest of the run. Applies to the task engine's planning only; every other phase, and a user-review run, is unchanged."* with: one headless session per planning node and per Phase A unit, pinned as today, then the engine session from the next open ledger entry; applies to the task engine's planning and Phase A; every other phase, and a user-review run, is unchanged. Keep every other clause.
- [ ] `docs/config.md` §5 row: the same change in that row's own words, keeping its link to `watcher.md` → `### Script-driven planning (opt-in pilot)` and its *"planning driver off for '<branch>': <reason>"* sentence.
- [ ] `package.json` → `validate:graphscene-schema`: add `-d cli/templates/scripts/flows/task_implementation.graph.json` immediately after the `task_setup.graph.json` operand.
- [ ] `docs/development.md` **Gate 3**: the sentence that lists *"the planning graph … the setup graph …"* names the implementation graph `cli/templates/scripts/flows/task_implementation.graph.json` too.

**Verification:**

- `jq empty schemas/devscene.config.schema.json` and `jq empty package.json` each exit 0.
- `git grep -n "task_implementation.graph.json" -- package.json docs/development.md` finds the new operand and the new sentence.
- `git grep -n "planning only" -- schemas/devscene.config.schema.json docs/config.md` prints nothing.
