### Task 20 — Validate the new graph, and say in the config descriptions that the driver runs a round's docs phase

**Goal:** The repository's schema validation covers the new graph, and the two descriptions of `execution.scriptDrivenPlanning` say what the driver now does.

**Depends on:** Task 1, `cli/templates/scripts/flows/user_review_docs_survey.graph.json`; Task 11, the behaviour described.

The behaviour: after a round's passing gates, with `phases.docs` on and the round's docs entry open, the driver surveys what changed since the branch's last docs survey, commits the target list, has each listed document written, reviewed and committed, updates the documentation index, and ticks `R5d`, a failure being logged. It then goes on to the round's branch statistics and the later steps. An engine session takes over at the round's docs entry only when the driver left it open, as it does for a committed target list it cannot read and a docs phase it found off; it then finishes the round, without the `endOfRunChecks`.

### Targets

- `package.json` — `validate:graphscene-schema`.
- `docs/development.md`, `schemas/README.md` — the two lists of validated graphs.
- `schemas/devscene.config.schema.json` — the `description` of `scriptDrivenPlanning`.
- `docs/config.md` — the `execution.scriptDrivenPlanning` row.

**Work:**

- [ ] `package.json`: `-d cli/templates/scripts/flows/user_review_docs_survey.graph.json` in `validate:graphscene-schema`, before the round's branch-statistics graph.
- [ ] `docs/development.md` (the paragraph on legs `3g` and `3h`) and `schemas/README.md`: the graph that runs a user-review round's docs phase, at the same place in each list.
- [ ] `schemas/devscene.config.schema.json` and `docs/config.md`: in the passage on a round, replace *"After a passing gate round, unless the round's docs entry is open, it updates the round's branch statistics"* with the behaviour above, and the sentence that an engine session takes over at the round's docs entry *"when that is open"* with the two cases. What either says of a task run stays. Only the description changes, no property.

**Verification:**

- Read in `package.json`: `validate:graphscene-schema` holds `-d cli/templates/scripts/flows/user_review_docs_survey.graph.json` once, directly before `-d cli/templates/scripts/flows/user_review_branch_statistics.graph.json`.
- `jq empty package.json` and `jq empty schemas/devscene.config.schema.json` each exit zero.
- `git diff schemas/devscene.config.schema.json` shows only the `description` of `scriptDrivenPlanning` changed.
- The schema validations themselves, legs `3a` and `3g`, are left to the Run gates phase; this task runs neither.
- The schema's description and the `docs/config.md` row state the same two cases, and neither says that an open docs entry alone stops the driver.
