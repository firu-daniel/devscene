### Task 16 — Update the setting's documentation, the graph validation and this repository's script copies

**Goal:** Describe the driven update where the setting is documented, validate the new graph in Gate 3, and bring this repository's own script copies up to date.

**Depends on:** Task 1 (the graph) and Task 14 (`autonomous-watcher.sh`). Each changed a file under `cli/templates/scripts/` whose copy under `scripts/` this task updates.

The fact for both descriptions: in a user-review round the driver also has the UI-test plan updated for the round's fixes, where `phases.qa` is on, and commits it. An engine session does everything from the round's next open step on, which is Run gates.

### Targets

- `schemas/devscene.config.schema.json`, `schemas/README.md`
- `docs/config.md`, `docs/development.md`
- `package.json`
- `scripts/flows/user_review_ui_test_plan.graph.json` (new), `scripts/autonomous-watcher.sh`

**Work:**

- [ ] The description of `execution.scriptDrivenPlanning` in the schema and its row in `docs/config.md` §5 state the fact above.
- [ ] `package.json` → `validate:graphscene-schema`: add the new graph after `user_review_fixes.graph.json`. Name it in the lists of validated graphs in `schemas/README.md` and in Gate 3 of `docs/development.md`.
- [ ] Copy the two template files byte for byte to their places under `scripts/`, keeping each file's mode.

**Verification:**

- `cmp` finds no difference between each of the two copies and its template.
- `package.json` and the schema parse as JSON, and the path `package.json` gained names a file that exists. Running the validation is left to the Run gates phase.
- The schema and `docs/config.md` agree on what the driver does in a round and on where the engine session starts.

**Deviations from plan:**

- `cp` was refused in this session, so the copies were not made with it. `scripts/autonomous-watcher.sh` took the template's four drift hunks through Edit, and `scripts/flows/user_review_ui_test_plan.graph.json` was written from the template's content. `cmp` against each template exits 0 with no output.
- **Assumption:** "keeping each file's mode" means the mode each copy already has in the index. `scripts/autonomous-watcher.sh` stays `100755`, while its template is `100644`. The new graph is `-rw-r--r--`, the same as its template and its sibling graphs under `scripts/flows/`. This is reversible with one `chmod`.
