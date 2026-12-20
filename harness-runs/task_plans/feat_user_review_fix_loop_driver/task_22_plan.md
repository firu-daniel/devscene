### Task 22 — Update the setting's documentation, the graph validation and this repository's script copies

**Goal:** Describe the driven fixes where the setting is documented, validate the new graph in Gate 3, and bring this repository's own script copies up to date.

**Depends on:** Task 4 (the graph), Task 18 (`harness-run-lib.sh`) and Task 20 (`autonomous-watcher.sh`). Each changed a file under `cli/templates/scripts/` whose copy under `scripts/` this task updates.

The fact for both descriptions: in a user-review round the driver also implements the plan's fixes, has each layer reviewed and commits each fix. An engine session does everything from the round's next open step on, which is the UI-test plan update, or Run gates where `phases.qa` is off.

### Targets

- `schemas/devscene.config.schema.json`, `schemas/README.md`
- `docs/config.md`, `docs/development.md`
- `package.json`
- `scripts/flows/user_review_fixes.graph.json` (new), `scripts/autonomous-watcher.sh`, `scripts/lib/harness-run-lib.sh`

**Work:**

- [ ] The description of `execution.scriptDrivenPlanning` in the schema and its row in `docs/config.md` §5 state the fact above.
- [ ] `package.json` → `validate:graphscene-schema`: add the new graph after `user_review_fix_planning.graph.json`. Name it in the lists of validated graphs in `schemas/README.md` and in Gate 3 of `docs/development.md`.
- [ ] Copy the three template files byte for byte to their places under `scripts/`, keeping each file's mode.

**Verification:**

- `cmp` finds no difference between each of the three copies and its template.
- `package.json` parses as JSON, and the path it gained names a file that exists. Running the validation is left to the Run gates phase.
- The schema and `docs/config.md` agree on what the driver does in a round and on where the engine session starts.
