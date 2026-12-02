### Task 13 — Re-render the self-adopted copies, wire the new fixtures and record the decision

**Goal:** Finish the branch at the repository root:

- The self-adopted planning graph and walker header match the shipped ones. `scripts/python/` links to this branch's GraphScene, which refuses a format-5 graph, so the self-adopted graph must move in the same merge, as #493 had to do after #492.
- The new GraphScene fixtures are validated by the root `package.json` scripts, and the gate labels name format 6.
- The repository's own documents record function nodes, format 6 and walk-state version 3.

**Depends on:**

- **Task 7.** It rewrote `cli/templates/scripts/flows/task_plan_writing.graph.json` at format 6 with function nodes, and its `flow-walker.sh` header names `formatVersion` `6`.
- **Tasks 2 and 3.** They added `graphscene/tests/fixtures/flow_graph/valid_function.json`, `vocabulary_negative_undeclared_function.json` and `schema_negative_function_without_function.json`, and raised every GraphScene graph to format 6.
- **Tasks 8–12.** These hold the facts the documents record:
  - `PlanningFunctions` (`devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`) replaces `PlanningHooks`;
  - a capped round is committed by the escalate act;
  - step mode passes calls through;
  - core-agreement check 11 is `function-bound`.

**How this task's implementer reads the conventions.** This is the catch-all task, so its implementer reads every configured layer's conventions document. The documents it edits describe work done in `graphscene`, `cli` and `devscene-flow-host`.

### Targets

- `scripts/flows/task_plan_writing.graph.json`, `scripts/flow-walker.sh` — self-adopted copies.
- `package.json` — `validate:graphscene-schema`, `validate:graphscene-schema:negative`.
- `scripts/run-gates.sh` — the `3g` and `3h` gate labels only.
- `docs/flow-graph-walker.md`
- `docs/development.md`, `schemas/README.md`, `ROADMAP.md`

**Work:**

- [ ] Self-adopted copies:
  - Copy `cli/templates/scripts/flows/task_plan_writing.graph.json` over `scripts/flows/task_plan_writing.graph.json` byte for byte.
  - In `scripts/flow-walker.sh`, make the same one-line header change Task 7 made: `formatVersion` / `5;` becomes `formatVersion` / `6;`.
- [ ] `package.json`:
  - `validate:graphscene-schema` gains `-d graphscene/tests/fixtures/flow_graph/valid_function.json` and `-d graphscene/tests/fixtures/flow_graph/vocabulary_negative_undeclared_function.json`.
  - `validate:graphscene-schema:negative` gains a chained `&& node schemas/validate.mjs test -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d graphscene/tests/fixtures/flow_graph/schema_negative_function_without_function.json --invalid`.

  In `scripts/run-gates.sh`, the `3g` / `3h` gate labels say `format-6` where they say `format-5`, and nothing else on those lines changes.
- [ ] `docs/flow-graph-walker.md`. Append **Changed 2026-12-01 (`feat_graphscene_function_nodes`).** after the last **Changed** entry of the *Format 4* section. It records:
  - format 6 with its added keys: `vocabulary.functions`, the `function` node kind, and `atomicWithPredecessor` on dispatch and function nodes;
  - walk-state version 3 with the `call` action and `awaiting: "call"`;
  - the planning graph's hooks moved onto function nodes, run by `PlanningFunctions`;
  - the capped-round commit in the escalate act as a residual for the commit-node branch;
  - step mode's pass-through.

  Append a matching dated **Changed** line under the driver section's **Commits and ledger flips.** bullet, naming `PlanningFunctions`. Earlier entries stay as written.
- [ ] `docs/development.md`:
  - **Gate 3**'s `3g` / `3h` paragraph and the vocabulary and static paragraphs after it say format 6. They name `valid_function.json` among the validated fixtures, and the function-name check among the vocabulary check's rules.
  - **Gate 13**'s `format-5` says format 6.

  `schemas/README.md` says format 6. `ROADMAP.md` → the GraphScene row of `## Scene products` adds the function node, its `FunctionHost` and the planning graph's commits on function nodes to *Shipped*, and says format 6 where it says format 5.
- [ ] Re-run the story index's `## Scope register` command entry verbatim. Confirm that every file it lists is a register row, and that each `change` row's document now matches this branch.

**Verification:**

- `cmp cli/templates/scripts/flows/task_plan_writing.graph.json scripts/flows/task_plan_writing.graph.json` exits `0`, and so does `cmp cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh`.
- `git grep -n '"formatVersion": 5' -- cli scripts graphscene devscene-flow-host` lists nothing.
- `git grep -nE 'format[- ]5' -- docs/development.md schemas/README.md ROADMAP.md scripts/run-gates.sh` lists nothing.
- The register command's file list is a subset of the register's rows.
