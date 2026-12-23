### Task 18 — Update the shipped descriptions of the driver

**Goal:** Make the descriptions that ship with the npm package say that the driver writes a docs catalog run's documents.

**Depends on:** Task 3, which ships `flows/docs_catalog_documents.graph.json`. Task 17, the last behaviour change: the driver checks and screens the checklist, then has each open entry but the `INDEX` written, reviewed and committed; the engine session builds the index and ends the run; an entry that cannot be written or committed keeps its box open and ends the run.

### Targets

- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts`: the comment on `scriptDrivenPlanning` and the one that names a docs catalog run's start

**Work:**

- [ ] Add the graph to the two lists of graphs only the run driver walks, as the one that writes a docs catalog run's documents, and correct any count beside them.
- [ ] In the state directory's README, say who writes the documents and ticks the boxes with the driver on and with it off, and that the engine session takes over at the `INDEX`. Say that a tick no commit holds is undone at the next launch.
- [ ] In `model.ts`, extend the two comments the same way. Change no type and no code.

**Verification:**

- `grep -rn "docs catalog run" cli/README.md cli/templates cli/src` finds no text that still says the engine session writes every document with the driver on.
- No file under `harness-runs/` changes.
