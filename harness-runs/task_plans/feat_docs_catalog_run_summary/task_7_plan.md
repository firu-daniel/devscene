### Task 7 — Add the section's two steps to the documents graph

**Goal:** Have the run driver's walk of a docs catalog run end by writing and committing the run's section, once no entry is open.

**Depends on:** Task 6, which binds two functions in the flow host: `write_catalog_summary`, answering `written`, `nothing` or `not_written`, and `commit_catalog_summary`, answering `committed` or `not_committed`.

**Where this task stops.** Only the shipped template changes. The copy under `scripts/flows/` is re-rendered after the merge. The whole-drive suites that walk the new nodes are Tasks 8 and 9, in the flow host's package.

### Targets

- `cli/templates/scripts/flows/docs_catalog_documents.graph.json` — the two nodes and the description.

**Work:**

- [ ] Vocabulary: add the outcomes `nothing`, `not_written` and `not_committed`, and the functions `write_catalog_summary` and `commit_catalog_summary`. `written` and `committed` are declared already.
- [ ] `next`: route `done` to a new node `write_summary`; `left` still goes to `documents_end`.
- [ ] `write_summary` (function `write_catalog_summary`): `written` to `commit_summary`, `nothing` and `not_written` to `documents_end`, `error` to `<ask>` resuming at itself.
- [ ] `commit_summary` (function `commit_catalog_summary`): flagged `"atomicWithPredecessor": true`, so no pause falls between the write and the commit; `committed` and `not_committed` to `documents_end`, `error` to `<ask>` resuming at itself.
- [ ] `description`: add what the two nodes do, that they run only when no entry is open, and that a section that could not be written or committed is logged and never parks the run.

**Verification:**

- The file is valid JSON, and every outcome and function a node uses is declared in `vocabulary`, with none declared and unused.
- Both function names are keys of `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py` → `CATALOG_FUNCTIONS`, and each node has an edge for every outcome its function answers.
- Each new node's `error` edge is `<ask>` resuming at that node, and `write_summary` is `commit_summary`'s only predecessor and carries no `atomicWithPredecessor` of its own.
