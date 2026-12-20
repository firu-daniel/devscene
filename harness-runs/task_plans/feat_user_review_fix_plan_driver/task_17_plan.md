### Task 17 — Update the setting's documentation, the graph validation and this repository's script copies

**Goal:** Say in the setting's schema and reference what the driver now does in a round, validate the new graph with the others, and bring this repository's own copies of the shipped scripts up to date.

**Depends on:** Task 2, which adds `cli/templates/scripts/flows/user_review_fix_planning.graph.json`; Task 15, the last to edit `cli/templates/scripts/autonomous-watcher.sh`; Task 16, whose wording in `cli/src/config/model.ts` the schema's description matches.

### Targets

- `schemas/devscene.config.schema.json`, `schemas/README.md`
- `docs/config.md`, `docs/development.md`
- `package.json`
- `scripts/autonomous-watcher.sh`, `scripts/flows/user_review_fix_planning.graph.json` (new)

**Work:**

- [ ] The setting's description in the schema, and its row in `docs/config.md`: in a user-review round the run driver does the start and the fix planning — the fix plan written, reviewed by the architecture reviewer and, with `phases.parity` on, the parity reviewer, and committed with the review file — and an engine session does everything from implementing the fixes on.
- [ ] `package.json` → `validate:graphscene-schema`: add the new graph after `user_review_setup.graph.json`.
- [ ] `schemas/README.md`, and Gate 3's paragraph in `docs/development.md`: add it to the lists of validated graphs, as the graph that plans a round's fixes.
- [ ] Copy the two script files byte for byte from `cli/templates/scripts/`.

**Verification:**

- `npm run validate:graphscene-schema` exits 0.
- `cmp` finds no difference between each copied file and its template, and `diff -rq cli/templates/scripts scripts` names no file that differs.

**Deviations from plan:**

- The plan expects `diff -rq cli/templates/scripts scripts` to name no file that differs. It names `test.sh` and `typecheck.sh`, which this task did not touch: their templates hold `{{name}}` and `{{command}}`, which `init` fills in, and `scripts/typecheck.sh` also carries this repository's own added steps. They are left as they are. No other file present in both trees differs.
