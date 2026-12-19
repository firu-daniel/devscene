### Task 2 — Extend the docs-survey graph to write, review and commit each document

**Goal:** Extend `cli/templates/scripts/flows/task_docs_survey.graph.json` so its walk goes on from a committed list through every document to the tick of the docs entry `Dd`, and correct this layer's two descriptions of the driver's docs phase.

**Decision.** The graph keeps its file name and its flow name, `task_docs_survey`. A ledger entry belongs to one row, `Dd` is this row's, and a new name would leave the old graph file behind in every adopting repository.

**Where this task stops.** It is data. The prompt headings are Task 3's, the agents' outcomes Task 9's, the functions Tasks 10 and 11's, and their binding Task 12's. The self-adopted copy and the schema's description are Task 17's.

### Targets

- `cli/templates/scripts/flows/task_docs_survey.graph.json`
- `cli/src/generators/outerLoopScripts.ts` (the comment above the graph's row)
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts` (a doc comment)

**Work:**

- [ ] Change three existing nodes. `check` gains `open` → `next`. `commit` and `land` route `committed` → `next` and gain `nothing` → `survey_end`. Everything else in `check`, `survey`, `commit`, `land`, `tick` and `survey_end` stays.
- [ ] Add these nodes. Every function node's `error` is `{"binding": "<ask>", "resume": <its own id>}`:

  | Node | Kind | Outcomes |
  |---|---|---|
  | `next` | function `next_docs_target` | `write` → `write`; `review` → `review`; `revise` → `revise`; `index` → `index`; `save` → `save`; `close` → `close`; `done` → `finish`; `error` |
  | `write` | dispatch `docs-writer` | `written` → `review`; `phase_disabled`, `blocker`, `error` → `close` |
  | `review` | dispatch `docs-reviewer` | `PASS` → `save`; `FAIL` → `next`; `phase_disabled`, `blocker`, `error` → `save` |
  | `revise` | dispatch `docs-writer` | `written` → `review`; `phase_disabled`, `blocker`, `error` → `save` |
  | `index` | dispatch `docs-writer` | `written` → `save`; `phase_disabled`, `blocker`, `error` → `close` |
  | `save` | function `commit_docs_document` | `committed` → `next`; `refused` → `close`; `recheck` → `next`; `error` |
  | `close` | function `close_docs_target` | `closed` → `next`; `stopped` → `finish`; `error` |
  | `finish` | function `finish_docs_list` | `finished` → `tick`; `error` |

  Declare the new outcomes and functions in the vocabulary. Declare `PASS` and `FAIL` with no `verdict`: GraphScene requires a counter on a cycle that a `fail` verdict opens, and a counter at its cap can only stop the run, while this phase must commit the document and go on. The limit of three revisions is `next_docs_target`'s.
- [ ] The dispatch nodes' `promptSource` is `instructions/docs_phase_instructions.md → ## Loop → ### The document dispatch` for `write`, `### The review dispatch` for `review`, `### The revision dispatch` for `revise` and `### The INDEX dispatch` for `index`. The heartbeats are `[D · docs write · iter {iteration}] → docs-writer`, `[D · docs review · iter {iteration}] → docs-reviewer`, `[D · docs revise · iter {iteration}] → docs-writer` and `[D · docs index · iter {iteration}] → docs-writer`.
- [ ] Rewrite the graph's `description` for the whole walk: what each new node does; why `PASS` and `FAIL` carry no verdict; that the walk ends with `Dd` open only for a list the engine session must continue and for a docs phase found off; that no failure to write, review or commit a document parks.
- [ ] `docs_catalog/README.md`, `model.ts` (`scriptDrivenPlanning`) and the comment in `outerLoopScripts.ts`: the driver makes the survey, writes, reviews and commits the documents and updates the index. In the README also correct when `needs_review.md` gains an entry: a review that still fails after its revisions, a review or revision that could not be made, and an instruction an agent reported instead of following. Say the engine session does this work when the driver is off, in a hands-on-review round, and for a list holding another run's section.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_docs_survey.graph.json` accepts the graph.
- Every declared outcome and function is used by a node, and every outcome a node uses is declared.

**Deviations from plan:**

- Evidence downgrade: GraphScene's own vocabulary and static checks were not run on the graph. `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_docs_survey.graph.json` was refused by the permission mode ("denied because Claude Code is running in don't ask mode"). The claim rests on the schema validation, which passed, and on a probe run through `scripts/scratch-run.sh`, which found no undeclared or unused outcome or function, no edge to a missing node or binding, no `resume` naming another node, and no unreachable node.
