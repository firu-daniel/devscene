### Task 17 — Update the setting's documentation, the graph validation and this repository's script copies

**Goal:** Describe the driven Run gates of a round where the setting is documented, validate the new graph in Gate 3, and bring this repository's own script copies up to date.

**Depends on:** Task 1 (the graph) and Task 15 (`autonomous-watcher.sh`). Each changed a file under `cli/templates/scripts/` whose copy under `scripts/` this task updates.

The fact for both descriptions: in a user-review round the driver also runs the round's gate rounds, and on a fail writes, checks and commits its test fix plan. An engine session makes the round's test fixes, and does everything from the round's next open step on.

### Targets

- `schemas/devscene.config.schema.json`, `schemas/README.md`
- `docs/config.md`, `docs/development.md`
- `package.json`
- `scripts/flows/user_review_run_gates.graph.json` (new), `scripts/autonomous-watcher.sh`

**Work:**

- [ ] The description of `execution.scriptDrivenPlanning` in the schema and its row in `docs/config.md` §5 state the fact above.
- [ ] `package.json` → `validate:graphscene-schema`: add the new graph after `user_review_ui_test_plan.graph.json`. Name it in the lists of validated graphs in `schemas/README.md` and in Gate 3 of `docs/development.md`.
- [ ] Copy the two template files byte for byte to their places under `scripts/`, keeping the mode each copy already has in the index; a new copy takes its template's mode.

**Verification:**

- `cmp` finds no difference between each of the two copies and its template.
- `package.json` and the schema parse as JSON, and the path `package.json` gained names a file that exists. Running the validation is left to the Run gates phase.
- The schema and `docs/config.md` agree on what the driver does in a round and on where the engine session starts.
  - **Deviations from plan:** `cp` was refused by the session's permission mode, so the two copies were made with the file tools (the watcher by applying the template's four hunks, the graph by writing its content); `cmp` against each template then reported no difference, and the modes are `100755` (watcher, kept) and `100644` (new graph, its template's). `npm run validate:graphscene-schema` was not run: deferred to the Run gates phase, as the task states.
