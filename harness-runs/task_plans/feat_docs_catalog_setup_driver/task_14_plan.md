### Task 14 — Validate the graph and update the setting's reference

**Goal:** Put the new graph under the repository's schema validation, and make the reference for `execution.scriptDrivenPlanning` cover a docs catalog run.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/docs_catalog_setup.graph.json`. Task 12, the last behaviour change: with the setting and `phases.docs` on, the driver checks a headless docs catalog run's checklist, screens it and commits an edit that passed; the engine session then goes on at the first open entry and does the rest, with no end-of-run checks.

### Targets

- `package.json`: the script `validate:graphscene-schema`
- `schemas/devscene.config.schema.json`: the description of `execution.scriptDrivenPlanning`
- `schemas/README.md`
- `docs/config.md`
- `docs/development.md`

**Work:**

- [ ] Add `-d cli/templates/scripts/flows/docs_catalog_setup.graph.json` to `validate:graphscene-schema`, after the user-review setup graph.
- [ ] Add the graph to the lists of validated graphs in `schemas/README.md` and in the leg `3g` paragraph of `docs/development.md`, as the graph that starts a docs catalog run.
- [ ] Add the docs catalog run's start to the setting's schema description and to its row in `docs/config.md`, two or three sentences each: what the driver does, that `phases.docs` must be on, and where the engine session takes over. Change neither the type nor the default.
- [ ] Leave the `endOfRunChecks` text in `docs/config.md` as it is. It already says a docs catalog run gets no checks, and that still holds.

**Verification:**

- Read the script: every graph file under `cli/templates/scripts/flows/` appears in it as a `-d` argument.
- The schema file still parses as JSON, and its change is inside the one `description` string.
