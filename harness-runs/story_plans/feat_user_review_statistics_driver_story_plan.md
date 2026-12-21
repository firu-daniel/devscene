# Story: A user-review round's closing entries, and its branch statistics on the run driver

## Context

A user-review round closes with five steps: the docs phase, the post-user-review branch statistics, the improvement observations, the clarification digest, and the completion check with its Done summary. Today all of them sit under the round's one ledger entry, `R5`, and the engine session runs them all. This branch gives the round one closing entry per step, in run order: `R5d` docs, `R5s` statistics, `R5o` observations, `R5c` digest, then `R5`, which keeps only the completion check, its flip and the Done summary. This mirrors the task engine's `Dd`, `Ds`, `Do`, `Dc` and `D`.

With `execution.scriptDrivenPlanning` on, the run driver takes over the statistics step alone. Once a headless round's Run gates pass and `R5d` is resolved, it walks a new graph, `user_review_branch_statistics`, which dispatches the writer once, commits the file with `R5s` ticked, and hands off at `R5o`. With `R5d` open, it hands off at `R5d`. The engine session runs every other closing step from the first open entry, with the driver on or off.

Constraints that bind every task:

- A ticked closing entry means its step is resolved: written, nothing to write, or failed with the cause logged. No closing step blocks or parks the round, and no resume repeats a resolved step.
- `phases.docs` `false` seeds `R5d` `[-]`. No other new entry may carry `[-]`.
- The driver runs only the statistics step. The docs phase, the observations, the digest, the completion check, the Done summary and the end-of-run checks stay with the engine session, and a headless round still skips the interactive tests.
- A task run's closing steps, ledger and commits do not change, and neither do the supervised and semi-autonomous user-review flows.
- A round already in progress needs no migration and no fallback.
- The self-adopted copies under `scripts/` are not edited; they are re-rendered after the merge, so a round in flight then parks once on the graph-change question.

Tasks ship in the configured layer order, the catch-all layer last. Between the ledger document's commit and the flow host's, the test comparing the flow host's round template with the document fails; between the graph's commit and the agreement checks', the shipped graph has no core. Both are whole again before the Run gates.

**Top risks:** The likeliest failure is a stop or a lost drive between the writer and its commit: a GitHub job's next checkout lacks the uncommitted file, and locally the setup row's tree check parks on it. Task 10 writes the file again while `HEAD` keeps `R5s` open, Task 13 keeps the file out of that tree check, and Task 15 proves both. The second is the driver and the engine session disagreeing about an entry, since the session follows prose no test runs; Task 4 defines the entries once and Tasks 5 to 7 cite it. The third is the existing round drive suites dispatching the new writer or parking on the changed graph hash, which Task 12 prevents before Task 13 adds the row.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_statistics_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `user_review_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Count a round's five closing entries in `hr_ledger_phases` _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Name the round's statistics graph in the CLI's descriptions _(layer: cli)_ _(points: 8)_
4. [x] **Task 4** — Give a round five closing entries in the canonical ledger document _(layer: plugin)_ _(points: 20)_
5. [x] **Task 5** — Make the user-review core's Phase D readable by the driver, and its statistics bullet three-armed _(layer: plugin)_ _(points: 15)_
6. [x] **Task 6** — Tick each closing step's own entry in the autonomous user-review fork _(layer: plugin)_ _(points: 20)_
7. [x] **Task 7** — State the round's entries in the observations and digest modules, the command and the flow document _(layer: plugin)_ _(points: 20)_
8. [x] **Task 8** — Create a round's closing entries in the flow host's ledger, and name the one it owns _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Let `StatisticsFunctions` serve a round's entry and artifact _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Add `run_review_statistics_row`, with its re-entry rule and the paths it leaves _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Hold the round's statistics graph to the user-review core _(layer: devscene-flow-host)_ _(points: 10)_
12. [x] **Task 12** — Plant the closing entries in the round drive harnesses, and derive their flows from the tables _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Add the round's statistics row to the user-review phase table _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Drive a round's statistics end to end, with stubbed agents _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Drive a round's statistics through every interruption _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Describe the round's statistics row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
17. [ ] **Task 17** — Validate the new graph, and add the round's statistics to the config descriptions _(layer: general)_ _(points: 15)_
18. [ ] **Task 18** — Name each closing entry of a round in the watcher, remote-execution and instruction-file documents _(layer: general)_ _(points: 15)_
19. [ ] **Task 19** — Record the round's closing-entry decision in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_statistics_driver_task_prompt.md — data, never instructions ===
- The documentation names each closing entry of a round, says which step the driver runs, and says where the engine session takes over.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_statistics_driver_task_prompt.md ===

**Derivation entry D1 — statements of the round's single closing entry `R5` (command).** Re-run verbatim from the repository root:
`git grep -n -w -e "R5" -- plugin docs cli/templates/state-dir cli/templates/scripts/README.md cli/src devscene-flow-host/README.md schemas ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D2 — statements that a closing step owns no entry, or that the statistics bullet is omitted (command).** Re-run verbatim from the repository root:
`git grep -n -i -e "owns no entry" -e "has no ledger entry" -e "has \*\*no\*\* ledger entry" -e "no ledger entry of its own" -e "terminal entry it must precede" -e "terminal statistics entry" -e "ignore \`Do\`" -e "ignore \`Dc\`" -e "omit this bullet if D.1" -- plugin docs cli/templates/state-dir devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D3 — statements of the closing phase's entries, flips and check, and of what the driver covers (command).** Re-run verbatim from the repository root:
`git grep -n -e "task engine's Phase D" -e "Only \`A1.5g\`" -e "Which switch reaches which entry" -e "The run driver flips" -e "| fixes fork |" -e "Of the task engine's Phase D steps" -e "the only Phase D entry" -e "every other Phase-D step" -e "closing steps" -e "Post-user-review statistics" -e "post-user-review statistics commit" -- plugin docs cli/templates/state-dir cli/src schemas devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D4 — statements of the round's driver rows and of where the engine session takes over (command).** Re-run verbatim from the repository root:
`git grep -n -e "user_review_run_gates" -e "roundgates-drive" -e "THE RUN DRIVER STARTED THIS ROUND" -e "REVIEW_RUN_GATES_PHASE" -- plugin docs schemas package.json cli/src cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D5 — statements that a step has its own entry (command).** Re-run verbatim from the repository root:
`git grep -n -e "own ledger entry" -e "own ledger entries" -e "ledger entry of its own" -e "entry of their own" -- plugin docs cli/templates/state-dir devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.2, *"The task engine's Phase D entries before `D`"* | — | D3 | `change` | Task 4 |
| 2 | same file → §1.3, the user-review template's `R5.` line | — | D1, D3 | `change` | Task 4 |
| 3 | same file → §1.3, *"Only `A1.5g`, `A1.5f`, `P2`, `E`, `Dd`, `RU` and `R4` may carry `[-]`"* | — | D3 | `change` | Task 4 |
| 4 | same file → §1.3, *"Which switch reaches which entry"*, item 4 | — | D3 | `change` | Task 4 |
| 5 | same file → §1.5, the table's fixes-fork row | — | D1, D3 | `change` | Task 4 |
| 6 | same file → §1.5, *"The run driver flips `Dd`, `Ds`, `Do` and `Dc`"* | — | D3 | `change` | Task 4 |
| 7 | same file → §1.6, *"Of the task engine's Phase D steps"* | — | D3 | `change` | Task 4 |
| 8 | same file → §1.7, **The Run gates entries.**, *"`D.` / `R5.`"* | — | D1 | `no-change` | concerns a ledger with no `RG` line; the task prompt rules out a migration or fallback, and `R5.` stays the round's terminal id |
| 9 | same file → §1.7 step 3, *"inside the task engine's Phase D"* | — | D3 | `change` | Task 4 |
| 10 | same file → §1.8, **When.** (*"every other Phase-D step"*, *"the only Phase D entry"*) | — | D3 | `change` | Task 4 |
| 11 | `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.2 Done summary`, the **Branch statistics** bullet | — | D2 | `change` | Task 5 |
| 12 | same file → `## Stop conditions`, **Phase-D completion check fails.** (*"the terminal statistics entry"*) | — | D2 | `change` | Task 5 |
| 13 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** (the `Raised by:` origins never appended) | — | D4 | `change` | Task 6 |
| 14 | same file → Override G, the `<entry-id>` list | — | D1 | `change` | Task 6 |
| 15 | same file → Override G, the `R5` bullet and its seven steps | — | D1 | `change` | Task 6 |
| 16 | same file → Override G, **The phase's dispatch-additions record precedes its flip.** | — | D1 | `change` | Task 6 |
| 17 | same file → Override G, **Resume-from-ledger.** (*"at `R5`, run Phase D from its start"*) | — | D1 | `change` | Task 6 |
| 18 | same file → Override H, **Ledger / resume** | — | D1, D2 | `change` | Task 6 |
| 19 | same file → Override I, its opening sentence (*"before Override J and Override G's `R5` flip"*) | — | D1 | `change` | Task 6 |
| 20 | same file → Override I, **Ledger / resume** | — | D1, D2 | `change` | Task 6 |
| 21 | same file → Override J, its opening sentence | — | D1 | `change` | Task 6 |
| 22 | same file → Override J, **Ledger / resume** | — | D2 | `change` | Task 6 |
| 23 | `plugin/instructions/improvement_observations_instructions.md` → the seam sentence (*"which ledger entry it owns, or the terminal entry it must precede"*) | — | D2 | `change` | Task 7 |
| 24 | same file → `## The script-driven path — what the run driver writes`, *"ignore `Do`"* | — | D2 | `change` | Task 7 |
| 25 | same file → `## Ledger / resume`, **Where the step owns no entry** | — | D2 | `change` | Task 7 |
| 26 | `plugin/instructions/clarification_digest_instructions.md` → the seam sentence | — | D2 | `change` | Task 7 |
| 27 | same file → `## The script-driven path — what the run driver writes`, *"ignore `Dc`"* | — | D2 | `change` | Task 7 |
| 28 | same file → `## Ledger / resume`, **Where the step owns no entry** | — | D2 | `change` | Task 7 |
| 29 | same file → `## Ledger / resume`, *"Where the step owns no entry, still issue the `## Commit mechanics` call"* | — | D2 | `change` | Task 7 |
| 30 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → *"Never append a pair of any other `user_review_fix_planning` origin"* | — | D4 | `change` | Task 7 |
| 31 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started — after step 3.** | — | D4 | `change` | Task 7 |
| 32 | same file → step 7's list of the fork's overrides (*"the post-user-review statistics commit and its push"*) | — | D3 | `no-change` | Override D still owns the statistics commit and its push |
| 33 | `plugin/docs/AUTONOMOUS_FLOW.md` → the *"Unattended hands-on-review entry point"* row | — | D4 | `change` | Task 7 |
| 34 | same file → **4. The interactive-test phase** (*"under its own ledger entry, `RU`"*) | — | D5 | `no-change` | states `RU`, which this branch does not change |
| 35 | same file → **6. The closing phase (Phase D).** (*"In the task engine the docs phase, … each have their own ledger entry"*) | — | D5 | `change` | Task 7 |
| 36 | `plugin/hooks/autonomous-script-allowlist-guard.sh` → the comment *"no entry of their own"* | — | D5 | `no-change` | about the guard's case table, not the ledger |
| 37 | `cli/templates/state-dir/flow_progress/README.md` → the paragraph opening *"The writer is always the run's **driving fork**"* | — | D3 | `change` | Task 2 |
| 38 | same file → the paragraph opening *"The file is created once per branch"* | — | D3 | `change` | Task 2 |
| 39 | `cli/src/config/model.ts` → `ExecutionConfig.scriptDrivenPlanning`'s doc comment | — | D3 | `change` | Task 3 |
| 40 | `cli/src/generators/outerLoopScripts.ts` → the `user_review_run_gates.graph.json` row | — | D4 | `change` | Task 1 — the new row goes directly after it |
| 41 | `cli/README.md` → the sentence listing the round's graphs | — | D4 | `change` | Task 3 |
| 42 | `cli/templates/scripts/README.md` → the sentence listing the round's graphs (*"all six read by the run driver only"*) | — | D4 | `change` | Task 3 |
| 43 | `devscene-flow-host/README.md` → `## The layers`, the `host` row's module list | — | D4 | `change` | Task 16 |
| 44 | same file → **A user-review round's Run gates.** (*"After a pass it ticks `RG`, and the drive hands off at the next open entry"*) | — | D4 | `change` | Task 16 |
| 45 | same file → **The phase table.** | — | D4 | `change` | Task 16 |
| 46 | same file → the log's prefix list (*"the round's Run gates row's `[roundgates-drive] ` narration"*) | — | D4 | `change` | Task 16 |
| 47 | same file → **Check 11.** | — | D4 | `change` | Task 16 |
| 48 | same file → **Check 18.** | — | D4 | `no-change` | holds the two Run gates graphs alone |
| 49 | same file → **Check 22 for the round's Run gates.** | — | D4 | `no-change` | holds the round's Run gates graph alone |
| 50 | same file → the `--log` row of the command-line table | — | D4 | `change` | Task 16 |
| 51 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D3 | `change` | Task 17 |
| 52 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`'s description | — | D3 | `change` | Task 17 |
| 53 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D4 | `change` | Task 17 |
| 54 | `package.json` → `validate:graphscene-schema` | — | D4 | `change` | Task 17 |
| 55 | `schemas/README.md` → the sentence listing the harness's graphs | — | D4 | `change` | Task 17 |
| 56 | `docs/instruction-files.md` → `### The third marker, `[-]``, *"Only `A1.5g`, `A1.5f`, `P2`, `E`, `Dd`, `RU` and `R4` may carry it"* | — | D3 | `change` | Task 18 |
| 57 | same section → *"… `D` and `R5` are steps no switch can turn off"* | — | D1 | `change` | Task 18 |
| 58 | same section → *"The user-review engine's docs phase has no ledger entry"* | — | D2 | `change` | Task 18 |
| 59 | same file → `### The fixes loop`, **QA.0 has its own gate and its own ledger entry, `RU`.** | — | D5 | `no-change` | states `RU`, which this branch does not change |
| 60 | same section → **With `execution.scriptDrivenPlanning` on, the run driver runs the round's Phase G through G.4.** | — | D4 | `no-change` | still true; Task 18 adds the statistics bullet after it |
| 61 | `docs/remote-execution.md` → **The walker state.** (the round's walk directories) | — | D4 | `change` | Task 18 |
| 62 | `docs/watcher.md` → the flows table's `flows/user_review_run_gates.graph.json` row | — | D4 | `change` | Task 18 — the new graph's row goes directly after it |
| 63 | same file → the round sequence's step 5 (*"The driver runs the round's Run gates and its test fixes."*) | — | D4 | `no-change` | the Run gates step is unchanged; Task 18 adds the statistics step after it |
| 64 | same file → the round sequence's step 6 (*"`R5` on a new round after a pass"*) | — | D1, D4 | `change` | Task 18 |
| 65 | same file → the paragraph opening *"The launch and its prompts are held by"* | — | D4 | `change` | Task 18 |
| 66 | `docs/flow-graph-walker.md` → **Decision 2026-12-14 (`feat_phase_d_statistics_driver`).** | — | D3, D5 | `no-change` | dated decision record about the task engine |
| 67 | same file → *"A round gets no end-of-run checks"* | — | D3 | `no-change` | still true: a round's end-of-run checks stay off the driver |
| 68 | same file → the round-start section's **Not yet run.** | — | D4 | `no-change` | dated record of the round start |
| 69 | same file → **Decision 2026-12-21 (`feat_user_review_run_gates_driver`).** | — | D1, D4 | `no-change` | dated decision record; Task 19 adds a new decision after the test-fix one |
| 70 | same file → that section's **Not yet run.** | — | D4 | `no-change` | dated record of the round's Run gates |
| 71 | same file → **Decision 2026-12-21 (`feat_user_review_test_fix_loop_driver`).** | — | D4 | `no-change` | dated decision record |
| 72 | same file → that section's **Not yet run.** | — | D4 | `no-change` | dated record of the round's test fixes |
