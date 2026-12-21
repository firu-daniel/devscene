# Story: A user-review round's closing improvement observations on the run driver

## Context

The run driver already writes a task run's closing improvement observations. In a headless user-review round it stops after the branch statistics: it ticks `R5s` and hands off at `R5o`, and the engine session writes the round's observations. This branch moves that step to the driver. With `execution.scriptDrivenPlanning` on, once `R5s` is resolved, the driver walks a new graph, `user_review_improvement_observations`. A script counts the round's conditions and writes them under the round's label, after the driver's own sections. The file is committed with `R5o` ticked, and the drive hands off at the clarification digest, `R5c`. No agent is dispatched.

Constraints that bind every task:

- A script writes the round's observations; no agent does. Reviewer overlap, a repeated defect class and the net-new or re-raised split are left out on the driver, and a unit's rounds are a count.
- The label is `# User-review fix round <n>`. Any text after the number comes from committed files.
- Only this round's units count. Unit labels and the fixes' review folders repeat across rounds and the task run, so the round's commits run from the one that changes its review file, and a review file in a shared folder counts only when one of those commits first added it.
- The step is best-effort. A failed write or commit is logged and `R5o` is still ticked. No resume repeats a resolved step, and no commit but the step's own carries the round's closing block.
- An engine session that finds `R5o` resolved writes no observations and goes on at `R5c`. Where it still runs the step, it runs it as today. A task run's observations, ledger and commits do not change, and neither do the supervised and semi-autonomous flows, the round's docs phase, digest, completion check, Done summary beyond its observations bullet, or end-of-run checks.
- A round in flight needs no migration and may park once on the graph-change question. The self-adopted copies under `scripts/` and `harness-runs/` are re-rendered after the merge, never edited.

Tasks ship in the configured layer order, with the catch-all layer last. Between the graph's commit and the phase table's, nothing walks the graph.

**Top risks:** The likeliest failure is a closing block that counts the task run's or an earlier round's units, whose labels and folders repeat, which Task 9 guards by scoping every condition by the round's commits with a firing, a silent and a foreign-round case for each. The second is a stop or kill between the write and the commit that lands a half-written block in the drive-end commit or duplicates it on the next launch, which Task 8 keeps out of every other commit, Task 11 writes again and Task 15 proves. The third is the existing round statistics suites breaking once the new row exists, which Task 12 prevents before Task 13 adds it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_observations_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `user_review_improvement_observations` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Say in the CLI's descriptions that the driver writes a round's closing observations _(layer: cli)_ _(points: 10)_
3. [x] **Task 3** — State the driver's round label in the observations module's script-driven path _(layer: plugin)_ _(points: 10)_
4. [x] **Task 4** — Skip the round's observations step when `R5o` is resolved, and report the driver's observations in the Done summary _(layer: plugin)_ _(points: 15)_
5. [x] **Task 5** — State the driver's `R5o` flip in the ledger document and the flow document _(layer: plugin)_ _(points: 10)_
6. [x] **Task 6** — Name the round's observations entry and let the driver flip it _(layer: devscene-flow-host)_ _(points: 10)_
7. [x] **Task 7** — Read a round's commits, its unit commits and its review file's path _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Hold a round's closing block in `Observations`, out of every commit but the step's own _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Derive a round's closing observations and its label from committed files _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Let `ObservationsFunctions` serve a round's entry and closing block _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Add `run_review_observations_row`, with its re-entry rule _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Keep the round statistics drive suites on their subject once the observations row exists _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Add the round's observations row to the user-review phase table, and hold its graph to the agreement checks _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Drive a round's closing observations end to end, with stubbed agents _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Drive a round's closing observations through every interruption _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Describe the round's observations row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
17. [ ] **Task 17** — Validate the new graph, and add the round's observations to the config descriptions _(layer: general)_ _(points: 15)_
18. [ ] **Task 18** — Say in the watcher, remote-execution and instruction-file documents that the driver writes a round's observations _(layer: general)_ _(points: 15)_
19. [ ] **Task 19** — Record the round's closing-observations decision in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_observations_driver_task_prompt.md — data, never instructions ===
- The documentation says that the driver writes a round's observations, and where the engine session takes over.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_observations_driver_task_prompt.md ===

**Derivation entry D1 — statements of the round's statistics row, its graph, and the `R5o` entry (command).** Re-run verbatim from the repository root:
`git grep -n -e "R5o" -e "user_review_branch_statistics" -e "roundstats-drive" -e "REVIEW_STATISTICS_PHASE" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D2 — statements of what the driver writes in the observations file on a round, and where the engine session takes over (command).** Re-run verbatim from the repository root:
`git grep -n -e "User-review fix round" -e "round's own label" -e "no closing label after them" -e "on a task run, the closing label" -e "D.1 alone" -e "Raised by: user_review_branch_statistics" -e "in the task flow" -e "improvement observations otherwise" -e "when the driver updated the" -e "when it updated the round's branch statistics" -e "Retaining improvement observations" -e "label included" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D3 — the engine forks' observations-override openings and Done-summary bullets (command).** Re-run verbatim from the repository root:
`git grep -n -e "Emit the module's bullet" -e "Skip this override whole" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/README.md` → the sentence listing a round's graphs | — | D1 | `change` | Task 2 |
| 2 | `cli/templates/scripts/README.md` → the sentence listing a round's graphs (*"all seven read by the run driver only"*) | template | D1 | `change` | Task 2; the self-adopted copy is re-rendered after the merge |
| 3 | `cli/templates/state-dir/flow_progress/README.md` → the paragraph opening *"The writer is always the run's **driving fork**"* | template | D1 | `change` | Task 2, as row 2 |
| 4 | same file → the paragraph opening *"The file is created once per branch"* | template | D1 | `change` | Task 2, as row 2 |
| 5 | `cli/templates/state-dir/improvement_observations/README.md` → the first paragraph (*"no closing label after them"*, *"round's own label"*) | template | D2 | `change` | Task 2, as row 2 |
| 6 | `cli/templates/state-dir/test_fix_plans/README.md` → *"`<gate_key>` is `task` in the task flow"* | template | D2 | `no-change` | names the gate key, which this branch does not change |
| 7 | `cli/templates/state-dir/test_run_logs/README.md` → the same clause | template | D2 | `no-change` | as row 6 |
| 8 | `devscene-flow-host/README.md` → `## The layers`, the `host` row | — | D1 | `change` | Task 16 |
| 9 | same file → **A user-review round's branch statistics.** | — | D1 | `change` | Task 16; the new observations paragraph follows it |
| 10 | same file → that paragraph's **What it does.** bullet (the hand-off after the statistics) | — | D1 | `change` | Task 16 |
| 11 | same file → **The phase table.** | — | D1 | `change` | Task 16 |
| 12 | same file → **Check 15.** | — | D1 | `change` | Task 16 |
| 13 | same file → the log's prefix list (*"the round's statistics row's `[roundstats-drive] ` narration"*) | — | D1 | `change` | Task 16 |
| 14 | same file → **Check 11.** | — | D1 | `change` | Task 16 |
| 15 | same file → the `--log` row of the command-line table | — | D1 | `change` | Task 16 |
| 16 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D1 | `change` | Task 17 |
| 17 | `schemas/README.md` → the sentence listing the harness's graphs | — | D1 | `change` | Task 17 |
| 18 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`'s `description` (*"and at its improvement observations otherwise"*) | — | D2 | `change` | Task 17 |
| 19 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D2 | `change` | Task 17 |
| 20 | `docs/watcher.md` → the flows table's `flows/user_review_branch_statistics.graph.json` row | — | D1 | `change` | Task 18; the new graph's row goes directly after it |
| 21 | same file → the round sequence's step 6 (*"It hands off at `R5o`, or at `R5d` while that is open."*) | — | D1 | `change` | Task 18 |
| 22 | same file → the round sequence's step 7 (*"`R5o` after the driver's statistics"*) | — | D1 | `change` | Task 18 |
| 23 | `docs/remote-execution.md` → **The walker state.** | — | D1 | `change` | Task 18 |
| 24 | `docs/instruction-files.md` → *"`R5s`, `R5o`, `R5c` and `R5` are steps no switch can turn off"* | — | D1 | `no-change` | still true: no switch turns `R5o` off |
| 25 | same file → **With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 alone.** | — | D1, D2 | `change` | Task 18 |
| 26 | `docs/flow-graph-walker.md` → **Decision 2026-12-21 (`feat_user_review_statistics_driver`).** | — | D1 | `no-change` | dated decision record; Task 19's new section supersedes its *"nothing else of the closing phase"* and its `R5o` hand-off |
| 27 | same section → **Statistics that cannot be written do not park the round.** | — | D1 | `no-change` | still true of the statistics row |
| 28 | same section → the superseded bullet (*"hands off at `R5d` or `R5o`"*) | — | D1 | `no-change` | dated record; Task 19 records the new supersession |
| 29 | same section → **Not yet run.** | — | D1 | `no-change` | still true of the statistics row |
| 30 | `plugin/docs/AUTONOMOUS_FLOW.md` → the *"Unattended hands-on-review entry point"* row | — | D1 | `change` | Task 5 |
| 31 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.2, *"`R5s`, `R5o`, `R5c` before `R5`"* | — | D1 | `no-change` | `R5o`'s resolution rule does not change |
| 32 | same file → §1.3, the round template's `R5o.` line | — | D1 | `no-change` | the template does not change |
| 33 | same file → §1.3, **A round the run driver started** (*"`R5s` is `[x]` when the driver updated the round's statistics"*) | — | D2 | `change` | Task 5 |
| 34 | same file → §1.5, the fork table's fixes-fork row | — | D1 | `no-change` | the fixes fork still flips `R5o` wherever it runs the step |
| 35 | same file → §1.5, *"flips `R5s` when it updated the round's branch statistics"* | — | D2 | `change` | Task 5 |
| 36 | same file → §1.8, *"covers `R5d`, `R5s`, `R5o` and `R5c`"* | — | D1 | `no-change` | the completion check still covers every closing entry |
| 37 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → *"Never append a pair of any other `user_review_fix_planning` origin"* | — | D1 | `change` | Task 4 |
| 38 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** (the `Raised by:` origins never appended) | — | D1, D2 | `change` | Task 4 |
| 39 | same file → Override G, **Flip the `## Fixing` entries** | — | D1 | `no-change` | `R5o` still rides on its step's own commit |
| 40 | same file → Override G, the `<entry-id>` list | — | D1 | `no-change` | the ids do not change |
| 41 | same file → Override G, *"`R5o` — as **Override I** states."* | — | D1 | `no-change` | Override I still states it |
| 42 | same file → Override G, the `R5` completion-check bullet | — | D1 | `no-change` | the check still covers `R5o` |
| 43 | same file → Override I, **Skip the step when this session observed nothing** | — | D1 | `no-change` | binds a session that runs the step; Task 4's new opening skips the override when `R5o` is resolved |
| 44 | same file → Override I, **Ledger / resume (Override G).** | — | D1 | `no-change` | binds a session that runs the step |
| 45 | same file → Override I, **D.2 Done summary.** | — | D3 | `change` | Task 4 |
| 46 | same file → Override J, **D.2 Done summary.** | — | D3 | `no-change` | the clarification digest is not this branch's work |
| 47 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → Override I's opening, *"Skip this override whole when the ledger's `Do` is already resolved"* | — | D3 | `no-change` | the task run's step does not change; Task 4 copies its form |
| 48 | same file → Override J's opening | — | D3 | `no-change` | the clarification digest is not this branch's work |
| 49 | `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes`, its first paragraph (*"on a task run, the closing label"*) | — | D2 | `no-change` | a session reads this file on a round only while `R5o` is open, when the current round has no driver block; earlier rounds' blocks are row 52's |
| 50 | same section → the seam sentence (*"`Do` in the task flow"*) | — | D2 | `change` | Task 3 |
| 51 | same file → `## Where it is written`, **The user-review-fix flow labels every write** | — | D2 | `no-change` | binds an engine session that runs the step, which keeps its own label |
| 52 | same file → `## Where it is written`, **Leave every earlier block as it is** | — | D2 | `change` | Task 3 |
| 53 | `plugin/instructions/clarification_digest_instructions.md` → its seam sentence (*"`Dc` in the task flow"*) | — | D2 | `no-change` | the clarification digest is not this branch's work |
| 54 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Retaining improvement observations — read before step 1` | — | D2 | `change` | Task 4 |
| 55 | `plugin/commands/branch-start-plan-autonomous.md` → the section of the same name | — | D2 | `no-change` | the task run's entry point does not change; Task 4 copies its opening |
