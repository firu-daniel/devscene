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

- [ ] `schemas/devscene.config.schema.json`: in `execution.scriptDrivenPlanning`'s `description`, the user-review round's two closing sentences, which read today "…; it also runs the round's gate rounds and, on a fail, writes, checks and commits its test fix plan. An engine session makes the round's test fixes, and does everything from the round's next open step on.", become "…; it also runs the round's gate rounds and, on a fail, writes, checks and commits its test fix plan, then implements each of its fixes, has each of the fix's layers reviewed and commits the fix with its review files before the next gate round. An engine session does everything from the round's closing steps on, and runs the round's whole Run gates where the gate launcher answers in-session." The content matches Task 16's wording of the model's doc comment; the phrasing is the description's own. Change no other sentence of the description, and keep the string valid JSON.
- [ ] `docs/config.md`: the `execution.scriptDrivenPlanning` row carries the same two sentences in its own phrasing ("It also runs the round's gate rounds and, on a fail, writes, checks and commits its test fix plan. An engine session makes the round's test fixes, and does everything from the round's next open step on."). Replace them with the same content as the schema's new text, writing `in-session` in backticks as the row does elsewhere, and keep the row's existing citations.
- [ ] `scripts/flows/user_review_run_gates.graph.json`: replace it with a byte copy of `cli/templates/scripts/flows/user_review_run_gates.graph.json`.

**Verification:**

- `cmp scripts/flows/user_review_run_gates.graph.json cli/templates/scripts/flows/user_review_run_gates.graph.json` prints nothing.
- `jq -r '.. | objects | select(has("scriptDrivenPlanning")) | .scriptDrivenPlanning.description' schemas/devscene.config.schema.json` prints the new text, and `jq empty schemas/devscene.config.schema.json` exits 0.
- `git grep -nE "up to its test fix|make and review the open test fixes|makes the round's test fixes" -- schemas/devscene.config.schema.json docs/config.md` finds nothing.
- `git grep -nF "commits the fix with its review files before the next gate round" -- schemas/devscene.config.schema.json` shows the description's new sentence.
