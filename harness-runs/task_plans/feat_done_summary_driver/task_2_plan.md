### Task 2 — Ship the `task_run_complete` graph, its shipped-table row and the configuration key's new wording

**Goal:** Ship the run-complete step's flow graph to adopters, beside the other graphs the run driver walks. Make `init` copy it into `<scriptsDir>/flows/`. Reword the model's doc comment for `execution.scriptDrivenPlanning` so it names the run-complete step.

**Story-wide facts this task acts on.**
- The run-complete step is the run driver's last Phase D row. It checks completion, writes the run summary with the main checkout's `run-summary.sh write <branch>`, and commits it with the ledger entry `D` ticked in the same commit.
- A failed summary write or a refused summary commit is logged, and `D` is still ticked alone. Only a failed completion check leaves `D` open, and it parks. Any function that fails outright, or a tick that does not land, parks at its own node.
- No session walks the graph. Its only reader is `devscene-run-driver`.
- A later `devscene-flow-host` task (Task 10) implements the four functions this graph names, in `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS`. Another (Task 12) holds the graph to that table in the core agreement checks. This task writes only the graph, and the names below are the contract both sides use.

### Targets

- `cli/templates/scripts/flows/task_run_complete.graph.json` (new).
- `cli/src/generators/outerLoopScripts.ts`: one `OUTER_LOOP_SCRIPTS` row.
- `cli/test/outer-loop-scripts.test.mjs`: one `WALKER_FILES` entry.
- `cli/src/config/model.ts`: the `scriptDrivenPlanning` doc comment.

**Work:**

- [ ] `task_run_complete.graph.json`: a format-6 graph modelled on `cli/templates/scripts/flows/task_clarification_digest.graph.json`, with the same key order and two-space indent.
  - Top level: `"flow": "task_run_complete"`, `"start": "check"`, `"entries": ["check"]`, and empty `counters`, `paths` and `reports`. Its `description` states that `check` runs the completion check over the ledger and the live phase settings, `write` writes the branch's run summary with the main checkout's `run-summary.sh`, `commit` commits it with `D` ticked, and `tick` ticks `D` alone when there is nothing to commit, the write failed or the commit did not land. It also states that the graph dispatches no agent, that only a failed check, a function that failed outright or a tick that did not land reaches `<ask>`, that `commit` is atomic with `write`, and that no session walks it.
  - `vocabulary.outcomes`: `complete`, `incomplete`, `written`, `nothing`, `not_written`, `committed`, `not_committed`, `landed_wrong` and `error` (`{"held": true}`).
  - `vocabulary.bindings`: `<ask>` (`interrupt`, `resumeOutcome` `answered`) and `<complete_end>` (`end`).
  - `vocabulary.functions`: `check_run_complete`, `write_run_summary`, `commit_run_summary` and `tick_run_complete`.
  - Nodes:
    - `check` (function `check_run_complete`): `complete` → `write`; `incomplete` → binding `<ask>`, resume `check`; `error` → `<ask>`, resume `check`.
    - `write` (function `write_run_summary`): `written` → `commit`; `nothing` → `tick`; `not_written` → `tick`; `error` → `<ask>`, resume `write`.
    - `commit` (function `commit_run_summary`, `"atomicWithPredecessor": true`): `committed` → `complete_end`; `not_committed` → `tick`; `error` → `<ask>`, resume `commit`.
    - `tick` (function `tick_run_complete`): `committed` → `complete_end`; `landed_wrong` → `<ask>`, resume `tick`; `error` → `<ask>`, resume `tick`.
    - `complete_end`: `terminal`, binding `<complete_end>`.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_run_complete.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` right after the `task_clarification_digest.graph.json` row. Put above it the comment form that row uses, naming the run-complete graph.
- [ ] `outer-loop-scripts.test.mjs`: add `['flows/task_run_complete.graph.json', 0o644]` after the `task_clarification_digest` entry of `WALKER_FILES`.
- [ ] `model.ts` → `HarnessExecution.scriptDrivenPlanning`'s doc comment: change *"and Phase D's branch statistics, improvement observations and clarification digest by script"* to *"and Phase D's branch statistics, improvement observations, clarification digest and run-complete step (the completion check, and the run summary committed with `D` ticked) by script"*. Leave the rest of the comment as it is. The schema's and `docs/config.md`'s matching wording is Task 19's (`general` layer, shipped last). Those three places then say the same thing.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- Read the graph back against the four node specs above: every function node has an `error` edge that is a binding edge to `<ask>` resuming at itself; `incomplete` is the only non-`error` outcome that leaves `D` open; and every other route reaches `complete_end`. Loading it through GraphScene's schema and static checks is Task 12's test, and validating it in gate `3g` is Task 19's.
