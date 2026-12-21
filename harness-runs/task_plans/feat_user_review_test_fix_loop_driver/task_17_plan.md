### Task 17 — Update the setting's documentation and this repository's graph copy

**Goal:** Make the configuration schema's description of `execution.scriptDrivenPlanning` and its `docs/config.md` row say what the driver now does in a round's Run gates. Bring this repository's own copy of the shipped graph level with the template.

**Depends on:**

- Task 8: `cli/templates/scripts/flows/user_review_run_gates.graph.json`, the file this task copies.
- Task 16: the wording of `cli/src/config/model.ts` → the `scriptDrivenPlanning` field's doc comment, which the schema's description matches.

**Where this layer stops.** Text and one byte copy. The schema's shape, the key's type and its default do not change, so no model, check or negative fixture changes.

### Targets

- `schemas/devscene.config.schema.json` (the setting's `description` only)
- `docs/config.md` (the `execution.scriptDrivenPlanning` row only)
- `scripts/flows/user_review_run_gates.graph.json`

**Work:**

- [ ] `schemas/devscene.config.schema.json`: in `execution.scriptDrivenPlanning`'s `description`, make the same replacement Task 16 makes in the model's doc comment. "its Run gates up to its test fixes (…)" and the engine-session clause that follows it become "its Run gates and its test fixes (each gate round's launch and wait, `RG` ticked on a pass, and on a fail the round's test fix plan written, checked by the architecture gate and committed, then each of its fixes implemented, reviewed layer by layer and committed with its review files before the next gate round, a plan with nothing fixable, a fix that cannot be made, a layer's fifth failed review and a fail at the round cap parking the round); the engine session takes over at the round's closing steps, and runs the round's whole Run gates when the gate launcher cannot run them sandboxed". Keep the string valid JSON.
- [ ] `docs/config.md`: the `execution.scriptDrivenPlanning` row's round clause, carrying the same content in the row's own phrasing, with the row's existing citations kept.
- [ ] `scripts/flows/user_review_run_gates.graph.json`: replace it with a byte copy of `cli/templates/scripts/flows/user_review_run_gates.graph.json`.

**Verification:**

- `cmp scripts/flows/user_review_run_gates.graph.json cli/templates/scripts/flows/user_review_run_gates.graph.json` prints nothing.
- `jq -r '.. | objects | select(has("scriptDrivenPlanning")) | .scriptDrivenPlanning.description' schemas/devscene.config.schema.json` prints the new text, and `jq empty schemas/devscene.config.schema.json` exits 0.
- `git grep -nE "up to its test fix|make and review the open test fixes" -- schemas/devscene.config.schema.json docs/config.md` finds nothing.
