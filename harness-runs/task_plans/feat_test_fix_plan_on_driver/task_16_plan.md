### Task 16 — Restate `execution.scriptDrivenPlanning` in the schema and `docs/config.md` §5

**Goal:** The key's schema description and its configuration-reference row say what the run driver now covers in Phase G: the gate round and, on `fail`, G.2's test fix plan, its architecture gate and G.3's commit. They also say where the engine session then starts.

**Depends on:** Task 2, which words the model's doc comment as *"…Phase G's gate round and its test fix plan (the round's launch, wait and `G` tick, and G.2's plan, its architecture gate and G.3's commit)…"*. Use the same parenthesis here so the key's places agree (`.claude/context/conventions.md` → `### The order files are created…`, item 1).

**Where this layer stops.** The description and the §5 row only. The key's type, default and check are unchanged, so `cli/src/config/check.ts` and the negative fixtures do not move. The hand-off facts this task restates are owned by `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, its driver paragraph. This task does not restate the parks.

### Targets

- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] **`schemas/devscene.config.schema.json` → `execution.properties.scriptDrivenPlanning.description`:**
  - Replace the one occurrence of *"Phase G's gate round (the round's launch, wait and G tick)"*, and the later bare *"Phase G's gate round;"*, with the wording above. The schema writes `G` unbackticked, as it does today.
  - Keep *"Phase D after a passing gate round, and Phase G otherwise"*. It is still true: the engine session starts at `G` when a committed plan has open entries, on `in-session` and at the round cap.
- [ ] **`docs/config.md` §5, the `execution.scriptDrivenPlanning` row:**
  - Make the same two replacements, backticking `G`.
  - Replace the sentence that names what hands the engine session Phase G (*"a round that fails, a launcher that answers `in-session` … or a G.0 arm past G.1 hands the engine session Phase G as written"*). The new sentence: a committed test fix plan with open entries, G.0's `fix` arm, a launcher that answers `in-session` and a `fail` at the round cap hand the engine session Phase G as written.
  - Keep its link to `flow-graph-walker.md` → `### Phase G — the Run gates row`.

**Verification:**

- `git grep -n -F "wait and G tick)" -- schemas` prints nothing.
- `git grep -n -F "a G.0 arm past G.1" -- docs/config.md` prints nothing.
- The schema still parses as JSON. Check by reading the edited string's quotes and escapes. The configuration-schema gate runs it at the end of the run.
