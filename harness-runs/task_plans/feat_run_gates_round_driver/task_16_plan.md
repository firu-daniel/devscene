### Task 16 — Validate the new graph and restate `execution.scriptDrivenPlanning`

**Goal:** Add the new flow graph to the root schema-validation script and to the gate documentation that lists it. Restate `execution.scriptDrivenPlanning`'s scope in the schema and in `docs/config.md`, so the key's four places agree with what the driver now runs.

**Depends on:**
- **Task 2**, which ships `cli/templates/scripts/flows/task_run_gates.graph.json`.
- **Task 5**, which restates the same scope in `cli/src/config/model.ts`'s doc comment: *"… the skeptic review and its fixes (Phase C2) and Phase G's gate round (the round's launch, wait and `G` tick) …"*.

The scope this task states: with the key on, a run the watcher launches drives Phase G's gate round too. G.0's round is derived, one gate round runs through the main checkout's launcher on a bubblewrap host, `G` is ticked on `pass`, and the engine session takes over at `D`. On `fail`, on `in-session` (no bubblewrap, as on macOS) and on a G.0 arm past G.1, the engine session takes over at `G` and runs Phase G as written.

**Where this layer stops.** This is the catch-all layer's share. Its files sit at the repository root and under `docs/` and `schemas/`; the layers below built what they describe. `docs/flow-graph-walker.md` and `docs/watcher.md` are Task 17's. The four places of the key are one contract (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1). This branch changes only their descriptions, never the key's shape, so `cli/src/config/check.ts` is untouched.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] **`package.json` → `validate:graphscene-schema`.** Add `-d cli/templates/scripts/flows/task_run_gates.graph.json` after the skeptic graph's `-d` argument.
- [ ] **`docs/development.md` → `## 5. Verifying a change`, the legs `3g` / `3h` paragraph.** Add the Run gates graph to the list of graphs leg `3g` validates, in the same position.
- [ ] **`schemas/devscene.config.schema.json` → `execution.properties.scriptDrivenPlanning.description`.** After the Phase C2 clause, add Phase G's gate round. Then restate where the engine session starts: Phase E on a run whose reviews resolved, Phase D after a passing gate round, and Phase G otherwise. Keep the description's existing sentences otherwise.
- [ ] **`docs/config.md` → §5, the `execution.scriptDrivenPlanning` row.** Make the same restatement. Name the bubblewrap condition and the `in-session` hand-off in one clause, and cite `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` (Task 17).

**Verification:**

- `grep -n 'task_run_gates.graph.json' package.json docs/development.md` shows one hit in each file. The graph's validation itself is gate leg `3g`, which Phase G's Run gates round runs; no unit runs it (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule`, point 1).
- The schema edit changes one `description` string only. `git diff -- schemas/devscene.config.schema.json` shows no other changed line, and the file still parses as JSON (`node -e "JSON.parse(require('fs').readFileSync('schemas/devscene.config.schema.json','utf8'))"` exits zero).
- Read the schema description, the `docs/config.md` row and `cli/src/config/model.ts`'s comment side by side: they name the same phases.
