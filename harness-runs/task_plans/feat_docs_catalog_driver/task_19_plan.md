### Task 19 — Validate the graph and update the setting's reference

**Goal:** Put the new graph under the repository's schema validation, and make the reference for `execution.scriptDrivenPlanning` cover a docs catalog run's documents.

**Depends on:** Task 3, which ships `cli/templates/scripts/flows/docs_catalog_documents.graph.json`. Task 17, the last behaviour change: with the setting and `phases.docs` on, the driver checks and screens a headless docs catalog run's checklist, then has each open entry but the `INDEX` written, reviewed, revised at most three times and committed with its box ticked. The engine session then builds the index and ends the run, with no end-of-run checks. An entry that cannot be written or committed keeps its box open and ends the run.

### Targets

- `package.json`: the script `validate:graphscene-schema`
- `schemas/devscene.config.schema.json`: the description of `execution.scriptDrivenPlanning`
- `schemas/README.md`
- `docs/config.md`
- `docs/development.md`

**Work:**

- [ ] Add `-d cli/templates/scripts/flows/docs_catalog_documents.graph.json` to `validate:graphscene-schema`, after `docs_catalog_setup.graph.json`.
- [ ] Add the graph to the lists of validated graphs in `schemas/README.md` and in the leg `3g` paragraph of `docs/development.md`, as the graph that writes a docs catalog run's documents.
- [ ] In the setting's schema description and its row in `docs/config.md`, replace the sentences saying that the driver only starts a docs catalog run. Keep each to two or three sentences. Change neither the type nor the default.
- [ ] Leave the `endOfRunChecks` text in `docs/config.md` as it is: a docs catalog run still gets no checks.

**Verification:**

- Every graph file under `cli/templates/scripts/flows/` appears in the script as a `-d` argument.
- The schema file still parses as JSON, and its change is inside the one `description` string.
