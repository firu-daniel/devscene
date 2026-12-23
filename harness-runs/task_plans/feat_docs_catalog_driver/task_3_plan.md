### Task 3 — Ship the `docs_catalog_documents` graph

**Goal:** Ship the graph the run driver walks to write, review and commit a docs catalog run's open entries.

**Depends on:** Task 2, whose headings the graph's `promptSource` values name: `### The write dispatch`, `### The review dispatch` and `### The revision dispatch` under `## Per-entry loop` of `plugin/instructions/docs_orchestration_instructions_autonomous.md`.

**Where this task stops.** The three functions are Tasks 9 and 10's, and the drive is Tasks 11 and 12's. The schema validation list is Task 19's.

### Targets

- `cli/templates/scripts/flows/docs_catalog_documents.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] Write the graph in format 6, flow `docs_catalog_documents`, start and only entry `next`, in the style of `task_docs_survey.graph.json` beside it. Its nodes and edges:

  | Node | Runs | Outcomes |
  |---|---|---|
  | `next` | function `next_catalog_entry` | `write` → `write`; `review` → `review`; `revise` → `revise`; `save` → `save`; `done` and `left` → `documents_end`; `error` → `<ask>`, resuming at `next` |
  | `write` | `docs-writer`, the write block | `written` → `review`; `phase_disabled`, `blocker` and `error` → `leave` |
  | `review` | `docs-reviewer`, the review block | `PASS`, `phase_disabled`, `blocker` and `error` → `save`; `FAIL` → `next` |
  | `revise` | `docs-writer`, the revision block | `written` → `review`; `phase_disabled`, `blocker` and `error` → `leave` |
  | `save` | function `commit_catalog_entry` | `committed` and `recheck` → `next`; `left` → `documents_end`; `error` → `<ask>`, resuming at `save` |
  | `leave` | function `leave_catalog_entry` | `left` → `documents_end`; `error` → `<ask>`, resuming at `leave` |
  | `documents_end` | terminal, bound `<documents_end>` | — |

- [ ] Give the dispatch nodes the heartbeats `[docs · write · iter {iteration}] → docs-writer`, `[docs · review · iter {iteration}] → docs-reviewer` and `[docs · revise · iter {iteration}] → docs-writer`. Declare no counter, and no verdict on `PASS` or `FAIL`: `next_catalog_entry` holds the limit of three revisions, since a graph cap can only stop the run, while a document still failing is committed.
- [ ] Say in `description`: what the graph does, that the `INDEX` entry is not its work, that an entry which cannot be written or committed ends the walk with its box open, that no ledger is written, and that the run driver is its only reader.
- [ ] Add the graph to `OUTER_LOOP_SCRIPTS` after `docs_catalog_setup.graph.json`, with that row's flags.
- [ ] Add it, mode `0o644`, at the same place in the list `cli/test/outer-loop-scripts.test.mjs` holds.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes, its byte-for-byte comparison of shipped files included.
- Every edge of the table above is in the file, and no route leads anywhere else.
