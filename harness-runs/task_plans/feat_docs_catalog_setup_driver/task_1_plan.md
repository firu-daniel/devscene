### Task 1 — Ship the `docs_catalog_setup` graph

**Goal:** Add the flow graph of a docs catalog run's start to the files `init` ships, so the run driver can find it in its `--flows` directory.

**Where this task stops.** It ships the graph file only. The function `check_docs_checklist` and the handling of the `missing` stop are Task 3's, and the engine that walks the graph is Task 4's. Nothing loads the graph until then.

### Targets

- `cli/templates/scripts/flows/docs_catalog_setup.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`: the shipped table `OUTER_LOOP_SCRIPTS`
- `cli/test/outer-loop-scripts.test.mjs`

**Source:** `cli/templates/scripts/flows/user_review_setup.graph.json`, whose screen nodes this graph reuses.

**Work:**

- [ ] Create the graph with `formatVersion` 6, `flow` `docs_catalog_setup`, `start` and `entries` `check_checklist`, and empty `counters`, `paths` and `reports`. Give it a `description` in the style of the source graph that says: the run driver alone walks it; it starts a docs catalog run; no ledger is written; every launch walks it from its start.
- [ ] Declare the bindings `<ask>` and `<screen_park>` as interrupts with `resumeOutcome` `answered`, `<no_checklist>` as a `stop` with `reasons` `["missing"]`, and `<setup_done>` as an `end`. Declare only the functions and outcomes the nodes below use, with `error` `held` as in the source graph.
- [ ] Add these nodes. Copy heartbeats, the reviewer's agent and `promptSource` from the source graph's node of the same name. Every `error` edge is `<ask>` resuming at its own node, except at `screen_review`.
  - `check_checklist`, function `check_docs_checklist`, heartbeat `[setup · preflight] → check_docs_checklist`: `present` → `screen_plan`; `missing` → binding `<no_checklist>`, reason `missing`.
  - `screen_plan`: `clear` → `commit_rescreened`; `screen` → `screen_review`; `unsafe` → `screen_park`.
  - `screen_park`: `parked` → `<screen_park>` resuming at itself; `discarded` and `clear` → `screen_plan`.
  - `screen_review`, dispatching `prompt-injection-reviewer`: `SAFE`, `UNSAFE` and `blocker` → `screen_verdict`; `error` → `<screen_park>` resuming at `screen_plan`.
  - `screen_verdict`: `safe` → `record_screened`; `parked` → `<screen_park>` resuming at itself; `discarded` and `absent` → `screen_plan`.
  - `record_screened`: `recorded` and `absent` → `screen_plan`.
  - `commit_rescreened`: `committed` and `clean` → `setup_done`; `changed` → `screen_plan`; `landed_wrong` → `<ask>` resuming at itself.
  - `setup_done`: terminal, binding `<setup_done>`.
- [ ] Leave out `write_ledger`, `commit_ledger`, `commit_screened`, `mark_screened`, `commit_marked` and `check_tree`: the run has no ledger, and today's run makes no check of the working tree.
- [ ] Add the row `docs_catalog_setup.graph.json` to `OUTER_LOOP_SCRIPTS` beside the other setup graphs, with `subdir` `flows`, `mode` `0o644`, `agentInvocable` `false` and a comment like its neighbours'. Add `['flows/docs_catalog_setup.graph.json', 0o644]` to the literal list in `cli/test/outer-loop-scripts.test.mjs`.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes, so `init` writes the graph byte for byte with mode `0o644`.
- Read the graph: every node is reachable from `check_checklist`, every declared outcome and function is used, and no edge carries `ledger`.
- No file under this repository's own `scripts/` changes. Those copies are re-rendered in a separate commit after the merge.
