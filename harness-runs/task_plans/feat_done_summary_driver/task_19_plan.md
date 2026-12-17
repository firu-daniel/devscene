### Task 19 — Describe the run-complete step in the configuration contract and validate its graph

**Goal:** Bring the three remaining descriptions of `execution.scriptDrivenPlanning` in step with the driver: the schema's `description`, the `docs/config.md` row, and (already done by Task 2) the model's doc comment. Add the new graph to the gate that validates every shipped flow graph against the format-6 schema.

**Depends on:**
- **Task 2**: it ships `cli/templates/scripts/flows/task_run_complete.graph.json`. It also changes `cli/src/config/model.ts`'s comment to *"… and Phase D's branch statistics, improvement observations, clarification digest and run-complete step (the completion check, and the run summary committed with `D` ticked) by script …"*. The schema and `docs/config.md` say the same thing in their own longer forms (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1: four places, one contract).
- **Task 14**: the driver's hand-off after a passing gate round is now `done`. No engine session is launched, unless `Dd` is open (docs on), which still hands off at `Dd`, or the launcher answered `in-session`, which hands off at `G`.

**Story-wide facts this task acts on.**
- The key's meaning is unchanged: off by default, read at run time from the main checkout, the task engine only. Only the list of phases the driver runs and where the engine session starts change.

### Targets

- `schemas/devscene.config.schema.json`: `execution.scriptDrivenPlanning` → `description`.
- `docs/config.md`: the `execution.scriptDrivenPlanning` row.
- `package.json`: the `validate:graphscene-schema` script.
- `docs/development.md`: **Gate 3**, leg `3g`'s list of graphs.

**Work:**

- [ ] `devscene.config.schema.json` → `description`:
  - In both places it says *"and Phase D's branch statistics, improvement observations and clarification digest"*, say *"and Phase D's branch statistics, improvement observations, clarification digest and run-complete step (the completion check, and the run summary committed with D ticked)"*.
  - Replace *"after a passing gate round, Phase D's docs entry when docs are on and its completion check otherwise"* with *"after a passing gate round, Phase D's docs entry when docs are on, and no engine session otherwise"*.
  - Change nothing else.
- [ ] `docs/config.md` → the `execution.scriptDrivenPlanning` row: the same two changes in its own words, `` `D` `` in backticks and *"its completion check otherwise"* becoming *"and no engine session otherwise"*. Keep every link and the rest of the row as it is.
- [ ] `package.json` → `validate:graphscene-schema`: add `cli/templates/scripts/flows/task_run_complete.graph.json` to the `-d` list right after `cli/templates/scripts/flows/task_clarification_digest.graph.json`, in the form that entry uses.
- [ ] `docs/development.md` → **Gate 3**, the `3g` sentence: after the clarification-digest graph, add *"the run-complete graph `cli/templates/scripts/flows/task_run_complete.graph.json`"*, in the list's form.

**Verification:**

- `grep -n "task_run_complete.graph.json" package.json docs/development.md` prints one line in each file. The validation itself runs in the Run gates round's leg `3g`, never in this unit.
- `grep -c "run-complete step" schemas/devscene.config.schema.json docs/config.md cli/src/config/model.ts` prints a non-zero count for each of the three files.
- `schemas/devscene.config.schema.json` still parses as JSON: `node -e "JSON.parse(require('fs').readFileSync('schemas/devscene.config.schema.json','utf8'))"` exits 0.
