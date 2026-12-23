# Story: The run driver runs a user-review round's docs phase

## Context

In a headless user-review round the run driver does every step but the docs phase. At the docs entry `R5d` it hands the round to an engine session, which then also runs the round's later closing steps, and the round gets no end-of-run checks. A task run's docs phase is already the driver's own, including over a target list that holds another run's section. This branch gives a round the same: with `execution.scriptDrivenPlanning` and `phases.docs` on, once the round's gates have passed, the driver walks a new graph, `user_review_docs_survey`. It surveys, writes, reviews and commits the documents, ticks `R5d`, and goes on to the closing steps and the end-of-run checks. No engine session starts.

Constraints that bind the whole story:

- The task run's docs modules are reused with the run and the ledger entry as parameters. Their defaults stay the task run's, so a task run's docs phase, commits and section do not change.
- `plugin/instructions/docs_phase_instructions.md` is the reference for the range, the takeover and the list format, and does not change.
- The docs phase is best-effort: a failure is logged and `R5d` is ticked. As in every other row, only a function that failed outright or a refused tick parks.
- What an unfinished docs step left modified does not park the next launch, and a finished one leaves nothing modified. A person's uncommitted edit of those files made at that point cannot be told apart, and that cost is accepted.
- A committed list that cannot be read, and a docs phase found off while `R5d` is open, still go to the engine session.
- A round in flight needs no migration and may park once on the graph-change question. The self-adopted copies under `scripts/` and `harness-runs/` are re-rendered after the merge, never edited here.

Tasks ship in the configured layer order, with the catch-all layer last. Until the phase table takes the new row, nothing walks the graph.

**Top risks:** The likeliest failure is a stop in the middle of a document that parks the next launch, or a refused commit that leaves a file modified after `R5d` is ticked; Tasks 7, 8 and 13 close these, and Tasks 16 and 17 prove it through whole drives. The second is a shared docs module that still reads or writes the task run's section when a round runs, which Tasks 4, 5 and 8 guard with cases over a list holding both. The third is a phase switched off, or a list broken, between two launches while a walk is saved past its check, which Task 9 closes.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_docs_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `user_review_docs_survey` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Say in the state-directory READMEs and the config model that the driver runs a round's docs phase _(layer: cli)_ _(points: 10)_
3. [x] **Task 3** — Keep the docs row's park answers from every agent and describe the row in the flow document _(layer: plugin)_ _(points: 10)_
4. [x] **Task 4** — Build and edit the target list's section of any run _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Survey, choose targets and commit documents for any run _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Let the driver flip `R5d`, report its push and undo its uncommitted tick _(layer: devscene-flow-host)_ _(points: 10)_
7. [x] **Task 7** — Name what an unfinished docs step leaves modified, and put it back _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Let `DocsSurveyFunctions` serve a round and leave nothing modified _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Add `run_review_docs_row`, with its re-entry rule _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Hold the round's docs graph to the agreement checks and to the task run's graph _(layer: devscene-flow-host)_ _(points: 10)_
11. [x] **Task 11** — Add the round's docs row to the user-review phase table _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Keep the round suites that hand off at `R5d` on their subject _(layer: devscene-flow-host)_ _(points: 10)_
13. [x] **Task 13** — Leave an unfinished docs step's files out of the round's working tree check _(layer: devscene-flow-host)_ _(points: 10)_
14. [x] **Task 14** — Drive a round's docs phase end to end, with stubbed agents _(layer: devscene-flow-host)_ _(points: 20)_
15. [x] **Task 15** — Drive a round's docs phase over earlier sections and through its hand-offs _(layer: devscene-flow-host)_ _(points: 20)_
16. [x] **Task 16** — Prove that a failed docs step parks no later launch _(layer: devscene-flow-host)_ _(points: 20)_
17. [x] **Task 17** — Drive a round's docs phase through every interruption _(layer: devscene-flow-host)_ _(points: 20)_
18. [x] **Task 18** — Describe the round's docs row in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
19. [x] **Task 19** — Prove the round's section counts the documents the driver wrote, skipped and left open _(layer: devscene-run-report)_ _(points: 5)_
20. [x] **Task 20** — Validate the new graph, and say in the config descriptions that the driver runs a round's docs phase _(layer: general)_ _(points: 15)_
21. [x] **Task 21** — Correct the watcher, remote-execution and instruction-file documents _(layer: general)_ _(points: 15)_
22. [ ] **Task 22** — Record the decision in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_docs_driver_task_prompt.md — data, never instructions ===
- The documentation says that the driver runs a round's docs phase, and when an engine session still takes a round over.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_docs_driver_task_prompt.md ===

**Derivation entry D1 — statements of the round's docs entry, and of the round's statistics row and graph, beside which the new ones go (command).** Re-run verbatim from the repository root:

```
git grep -n -o -e "R5d" -e "user_review_branch_statistics" -e "roundstats-drive" -e "REVIEW_STATISTICS_PHASE" -- "*.md" "schemas/*.json" ":!harness-runs/*/feat*" ":!harness-runs/*/fix*" ":!harness-runs/*/chore*" ":!harness-runs/*/refactor*" ":!examples"
```

**Derivation entry D2 — statements of who runs a round's docs phase, and of the docs row's modules (command).** Re-run verbatim from the repository root:

```
git grep -n -o -i -E "round's docs (entry|phase|row)|in a hands-on-review round|three cases the|no docs entry|run_docs_survey_row|DocsSurveyFunctions|unfinished_digest_paths|DOCS_SURVEY_FUNCTIONS|tick_docs_survey" -- "*.md" "schemas/*.json" ":!harness-runs/*/feat*" ":!harness-runs/*/fix*" ":!harness-runs/*/chore*" ":!harness-runs/*/refactor*" ":!examples"
```

**Derivation entry D3 — the conventions documents (command).** Re-run verbatim from the repository root:

```
git grep -n -o -e "row_ran" -- .claude/context
```

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/README.md` → the sentence listing the graphs only the run driver walks | — | D1 | `change` | Task 1 |
| 2 | `cli/templates/scripts/README.md` → the sentence listing the same graphs | template | D1 | `change` | Task 1; the self-adopted copy is re-rendered after the merge |
| 3 | `cli/templates/state-dir/flow_progress/README.md` → the paragraph saying which entries the driver flips | template | D1 | `change` | Task 2 |
| 4 | same file → that paragraph's list of the four best-effort closing steps | template | D1 | `no-change` | still true |
| 5 | same file → the paragraph saying where the engine session continues | template | D1 | `change` | Task 2 |
| 6 | `harness-runs/flow_progress/README.md` → both paragraphs | self-adopted | D1 | `no-change` | `init`'s output, re-rendered from the template after the merge |
| 7 | `cli/templates/state-dir/docs_catalog/README.md` → *"The engine session does this work instead when the driver is off, in a hands-on-review round"* | template | D2 | `change` | Task 2 |
| 8 | `devscene-flow-host/README.md` → `## The layers`, the `host` row | — | D1, D2 | `change` | Task 18 |
| 9 | same file → the `host` bullet naming each step's functions | — | D2 | `change` | Task 18 |
| 10 | same file → **A user-review round's start.** | — | D1 | `change` | Task 18 |
| 11 | same file → **A user-review round's branch statistics.** | — | D1 | `change` | Task 18: its **What it does.** says the drive hands off while `R5d` is open; its lead does not change |
| 12 | same file → **A user-review round's clarification digest.** → **What an interrupted drive left.** | — | D2 | `no-change` | states the digest alone |
| 13 | same file → **The phase table.** | — | D1 | `change` | Task 18 |
| 14 | same file → **Check 15.** | — | D1 | `change` | Task 18 |
| 15 | same file → the observations' and the log's prefix list, and the `--log` row of the command-line table | — | D1 | `change` | Task 18 |
| 16 | same file → **Check 11.** | — | D1, D2 | `change` | Task 18 |
| 17 | same file → **Check 14.**, its `tick_docs_survey` mention | — | D2 | `no-change` | holds the function, which both graphs share |
| 18 | `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md` → the `R5d` line | — | D1 | `no-change` | the ledger's text does not change |
| 19 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D2 | `change` | Task 20 |
| 20 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`'s `description` | — | D2 | `change` | Task 20 |
| 21 | `schemas/README.md` → the sentence listing the harness's graphs | — | D1 | `change` | Task 20 |
| 22 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D1 | `change` | Task 20 |
| 23 | `docs/watcher.md` → the `flows/user_review_branch_statistics.graph.json` row | — | D1 | `change` | Task 21: the new graph's row goes before it, and its ordinal moves |
| 24 | same file → the round sequence's steps 6 and 10 | — | D1 | `change` | Task 21 |
| 25 | `docs/remote-execution.md` → **The walker state.** | — | D1 | `change` | Task 21 |
| 26 | `docs/instruction-files.md` → which entries may carry `[-]`, and *"`phases.docs` reaches `R5d` in a round"* | — | D1 | `no-change` | still true |
| 27 | same file → *"In the user-review engine the list alone holds the phase's progress, because that engine's ledger has no docs entry."* | — | D2 | `change` | Task 21 |
| 28 | same file → **With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 …** | — | D1 | `change` | Task 21 |
| 29 | `docs/flow-graph-walker.md` → `### A user-review round's closing entries` | — | D1 | `no-change` | dated record; Task 22's section supersedes the hand-off at `R5d` |
| 30 | same file → `### Phase D — the docs survey row`, `### Phase D — the docs row writes the documents`, `### Phase D — the docs row after another run's survey` | — | D2 | `no-change` | dated records of the task run's row, which does not change |
| 31 | same file → `### A user-review round's clarification digest` | — | D2 | `no-change` | dated record of the digest alone |
| 32 | `plugin/docs/AUTONOMOUS_FLOW.md` → the *"Unattended hands-on-review entry point"* row | — | D1 | `change` | Task 3 |
| 33 | same file → **6. The closing phase (Phase D).** | — | D2 | `change` | Task 3 |
| 34 | `plugin/instructions/autonomous_pause_and_ledger.md` → every `R5d` mention | — | D1 | `no-change` | the template, the resolution rule, the session's own flip and the check do not change |
| 35 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → *"Never append a pair of any other `user_review_fix_planning` origin"* | — | D1 | `change` | Task 3 |
| 36 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** | — | D1 | `change` | Task 3 |
| 37 | same file → the flip list, `R5`'s completion check and Override H | — | D1 | `no-change` | the engine session's docs phase, which the task prompt excludes |
| 38 | `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, the rows `row_ran` is handed to | — | D3 | `no-change` | a conventions document, never a task's target; falsified by Task 11 and raised for a supervised follow-up |
