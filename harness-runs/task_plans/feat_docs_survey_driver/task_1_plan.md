### Task 1 — Add the docs-survey flow graph and ship it with the outer-loop scripts

**Goal:** Add `cli/templates/scripts/flows/task_docs_survey.graph.json`, the graph the run driver walks for the docs entry `Dd`, and register it so `init` copies it into an adopting repository.

**Where this task stops.** It adds data and its registration. The three functions the graph names are Task 9's, the heading `survey`'s `promptSource` names is Task 3's, the phase-table row is Task 11's, and the self-adopted copy under `scripts/flows/` and the root `package.json` validate list are Task 15's.

### Targets

- `cli/templates/scripts/flows/task_docs_survey.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] Create the graph in the shape and formatting of `cli/templates/scripts/flows/task_branch_statistics.graph.json`: `formatVersion` 6, `flow` `task_docs_survey`, `start` and the one `entries` item `check`, empty `counters`, `paths`, `reports` and `predicates`. Vocabulary outcomes: `survey`, `written`, `listed`, `nothing`, `not_surveyed`, `targets`, `targets_none`, `phase_disabled`, `blocker`, `committed`, `not_committed`, `recheck`, `landed_wrong`, and `error` with `held: true`. Bindings: `<ask>` (`interrupt`, `resumeOutcome` `answered`) and `<survey_end>` (`end`). Functions: `check_docs_survey`, `commit_docs_targets`, `tick_docs_survey`.
- [ ] Give it exactly these nodes. Every function node's `error` is `{"binding": "<ask>", "resume": <its own id>}`:

  | Node | Kind | Outcomes |
  |---|---|---|
  | `check` | function `check_docs_survey` | `survey` → `survey`; `written` → `land`; `listed` → `survey_end`; `nothing` → `tick`; `not_surveyed` → `tick`; `error` |
  | `survey` | dispatch, agent `docs-writer` | `targets` → `commit`; `targets_none` → `commit`; `phase_disabled` → `survey_end`; `blocker` → `tick`; `error` → `tick` |
  | `commit` | function `commit_docs_targets`, `atomicWithPredecessor: true` | `committed` → `survey_end`; `not_committed` → `tick`; `recheck` → `check`; `error` |
  | `land` | function `commit_docs_targets`, not flagged | the same as `commit` |
  | `tick` | function `tick_docs_survey` | `committed` → `survey_end`; `landed_wrong` → `<ask>` resuming at `tick`; `error` |
  | `survey_end` | terminal | binding `<survey_end>` |

  `phase_disabled` ends the walk with `Dd` open, because an entry whose phase never ran is never ticked (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.5 Who flips`). `check` answers `listed` for the same reason when it finds the docs phase off.

  `survey`'s `heartbeat` is `[D · docs survey · iter {iteration}] → docs-writer`, and its `promptSource` is `instructions/docs_phase_instructions.md → ## What to survey → ### The survey dispatch`. `land` is a node of its own because a node flagged `atomicWithPredecessor` may have only one predecessor (`graphscene/src/graphscene/engine/static_check.py` → `_atomic_one_predecessor`).
- [ ] Write the graph's `description`, saying: `check` decides whether the branch needs a survey and reads a list an earlier session left; `survey` dispatches `docs-writer` once and its targets are written to the list; `commit` and `land` commit the list, with the docs entry ticked when there is nothing to write; `tick` ticks that entry alone after a failure; a committed list with targets ends the walk with the entry open, for the engine session, and so does a docs phase found off, whose entry is never ticked; no failure of the survey or of the list's commit parks; no session walks this graph, whose only reader is `devscene-run-driver`.
- [ ] Add the `OUTER_LOOP_SCRIPTS` row `{ file: 'task_docs_survey.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }` in `cli/src/generators/outerLoopScripts.ts`, between the Run gates and branch-statistics graphs, with the two-line comment its neighbours carry.
- [ ] Add `['flows/task_docs_survey.graph.json', 0o644]` at the same place in `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs`.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes: a fixture `init` lands the graph verbatim under `scriptsDir`, and a re-run keeps it.
- Every outcome a node uses is declared in the vocabulary, and every declared outcome and function is used by a node.
