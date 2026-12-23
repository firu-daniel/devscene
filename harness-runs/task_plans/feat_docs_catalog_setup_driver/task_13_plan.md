### Task 13 — Update the shipped descriptions of the driver

**Goal:** Make the CLI package's own descriptions of the run driver cover a docs catalog run.

**Depends on:** Task 12, the last behaviour change. What to describe: with `execution.scriptDrivenPlanning` and `phases.docs` on, the driver starts a headless docs catalog run by walking `flows/docs_catalog_setup.graph.json`. It checks that the checklist is there, runs the prompt-injection screen over it and commits an edit that passed. The engine session then goes on at the first open entry and does the rest of the run. The driver writes no ledger and runs no end-of-run check for it.

### Targets

- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts`: the doc comment on `scriptDrivenPlanning`

**Work:**

- [ ] In `cli/README.md` and `cli/templates/scripts/README.md`, add the graph to the list of those only the run driver walks, as the setup graph for the start of a docs catalog run. Correct *"eleven"*, *"all eleven"* and *"its two setup graphs"* so that no count is left wrong; dropping the count is better than raising it.
- [ ] In `cli/templates/state-dir/docs_catalog/README.md`, add to the checklist's description who checks and screens it with the driver on, and that the engine session still ticks its boxes. Say that an edit made to answer a screen park is committed once it passes. Leave the target list's text as it is.
- [ ] In `cli/src/config/model.ts`, add the docs catalog run's start to the comment, in one clause.

**Verification:**

- `grep -nE "eleven|two setup graphs" cli/README.md cli/templates/scripts/README.md` finds no sentence that miscounts the graphs.
- `cli/src/config/model.ts` changes in its comment only.

**Deviations from plan:**

- The doc comment on `scriptDrivenPlanningEnabled` in `cli/src/config/model.ts` lists the same runs as the one on `scriptDrivenPlanning`, so it gained the docs catalog run's start too. Comment only.
