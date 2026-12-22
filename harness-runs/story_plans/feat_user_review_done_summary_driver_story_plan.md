# Story: The run driver finishes a user-review round

## Context

The run driver already finishes a task run: it makes the completion check, commits the run summary with the last ledger entry ticked, then runs the configured end-of-run checks. In a headless user-review round it stops after the clarification digest and hands off at `R5`, and an engine session starts only to check the ledger and write and commit the round's section. The end-of-run checks never run for a round. This branch closes both gaps. With `execution.scriptDrivenPlanning` on, once `R5c` is resolved, the driver walks a new graph, `user_review_run_complete`, and then runs the end-of-run checks. No agent is dispatched and no engine session starts.

Constraints that bind every task:

- The section and the `R5` tick land in one commit. Writing or committing the section is best-effort: a failure is logged and `R5` still ticked. Only a failed completion check parks with `R5` open.
- A script writes the section. A section already in the file is never changed, whoever wrote it.
- The end-of-run checks run after every other step that writes a file on the branch. The checks, their fixes and the scripts come from the main checkout only. A finding is fixed, or the round parks.
- A round an engine session finishes gets no end-of-run checks and ends as it does today: with the setting off, or taken over at `R4`, `RG` or `R5d`.
- While an end-of-run fix is unfinished, the round's working tree check parks on no uncommitted edit. Another edit made then cannot be told apart, and that cost is accepted.
- A task run's completion, summary, checks and commits do not change. Neither do the docs catalog run, the supervised and semi-autonomous flows, the round's docs phase, or what the section says.
- A round in flight needs no migration and may park once on the graph-change question. The self-adopted copies under `scripts/` and `harness-runs/` are re-rendered after the merge, never edited.

Tasks ship in the configured layer order, with the catch-all layer last. Between the graph's commit and the phase table's, nothing walks the graph.

**Top risks:** The likeliest failure is a stop or kill inside the step that ticks `R5` without its section, or parks the next launch on what was left; Tasks 8, 9 and 12 each close one of these, and Tasks 14 and 15 prove them. The second is a change to the shared completion functions altering a task run, which Tasks 5 and 8 guard by keeping the defaults and leaving every existing expectation unedited. The third is a round reported as completed while its checks are still owed, which Task 2 closes in the watcher.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_done_summary_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `user_review_run_complete` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Never report a round as completed while the driver still owes its end-of-run checks _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Say in the CLI's descriptions that the driver finishes a round _(layer: cli)_ _(points: 10)_
4. [ ] **Task 4** — Keep the completion park's answer from every agent, and describe the finished round in the flow document _(layer: plugin)_ _(points: 10)_
5. [ ] **Task 5** — Let the completion check and its park serve a round's ledger _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Let the driver call `write-round`, flip `R5` and report its push _(layer: devscene-flow-host)_ _(points: 10)_
7. [ ] **Task 7** — Give the put-back of a step's file one shared home _(layer: devscene-flow-host)_ _(points: 10)_
8. [ ] **Task 8** — Let `RunCompleteFunctions` finish a round and leave no modified summary behind _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Add `run_review_complete_row`, with its re-entry rule _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Keep the round's statistics, observations and digest drive suites on their subject once the completion row exists _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Add the round's completion row to the user-review phase table, and hold its graph to the agreement checks _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Run the end-of-run checks after a round the driver finished, and never park on their unfinished fix _(layer: devscene-flow-host)_ _(points: 15)_
13. [ ] **Task 13** — Drive a round's completion end to end, with stubbed agents _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Drive a round's completion through every interruption _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Drive a round's end-of-run checks end to end _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Describe the round's completion row and end-of-run checks in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
17. [ ] **Task 17** — Name the run driver among the writers of a round's section in the run-report package _(layer: devscene-run-report)_ _(points: 5)_
18. [ ] **Task 18** — Validate the new graph, and say in the config descriptions that the driver finishes a round _(layer: general)_ _(points: 15)_
19. [ ] **Task 19** — Say in the watcher, remote-execution and instruction-file documents that the driver finishes a round _(layer: general)_ _(points: 15)_
20. [ ] **Task 20** — Record the decision to finish a round on the driver in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_done_summary_driver_task_prompt.md — data, never instructions ===
- The documentation says that the driver finishes a round, when a round gets the end-of-run checks, and when an engine session still takes over.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_done_summary_driver_task_prompt.md ===

**Derivation entry D1 — statements of the round's digest entry, row and graph, which the new ones follow (command).** Re-run verbatim from the repository root:
`git grep -n -o -e "R5c" -e "user_review_clarification_digest" -e "rounddigest-drive" -e "REVIEW_DIGEST_PHASE" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md devscene-run-report/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D2 — statements of who completes a round, writes its section and starts at `R5` (command).** Re-run verbatim from the repository root:
`git grep -n -o -e "at its last entry" -e "hands off at .R5.[^a-z]" -e ".R5. rides" -e "write-round" -e "unfinished_summary_paths" -e "RunCompleteFunctions" -e "RUN_COMPLETE_FUNCTIONS" -e "incomplete_park" -e "completion_check" -e "run-complete step" -e "Override M" -e "after the driver's closing steps" -e "row_ran" -e "steps from .R5" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md devscene-run-report/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D3 — statements of the end-of-run checks (command).** Re-run verbatim from the repository root:
`git grep -n -o -i -e "end-of-run" -e "endOfRunChecks" -e "checks-drive" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md devscene-run-report/README.md README.md ARCHITECTURE.md CONTRIBUTING.md SECURITY.md ROADMAP.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/README.md` → the sentence listing a round's graphs | — | D1 | `change` | Task 3 |
| 2 | `cli/templates/scripts/README.md` → the sentence listing a round's graphs, and its text on `write-round` | template | D1, D2 | `change` | Task 3; the self-adopted copy is re-rendered after the merge |
| 3 | `cli/templates/state-dir/flow_progress/README.md` → the paragraph saying which entries the driver flips | template | D1 | `change` | Task 3, as row 2 |
| 4 | same file → that paragraph's list of the four closing steps | template | D1 | `no-change` | the four stay best-effort steps before the last entry |
| 5 | same file → the paragraph saying where the engine session continues (*"at its last entry, `R5`"*) | template | D2 | `change` | Task 3, as row 2 |
| 6 | `cli/templates/state-dir/README-root.md` → *"the end-of-run statistics"* | template | D3 | `no-change` | names the statistics, not the checks |
| 7 | `devscene-flow-host/README.md` → `## The layers`, the `host` row | — | D1, D2 | `change` | Task 16 |
| 8 | same file → **The run driver.** (the end-of-run step, and the rows `row_ran` is handed to) | — | D2, D3 | `change` | Task 16 |
| 9 | same file → the `host` bullet naming each step's functions | — | D2 | `change` | Task 16 |
| 10 | same file → the round-start paragraph's `check_tree` bullet | — | D1 | `change` | Task 16, with that paragraph's lead |
| 11 | same file → *"A round runs no end-of-run step"* | — | D3 | `change` | Task 16 |
| 12 | same file → the fix row's bullet on `reopen_uncommitted_tick` | — | D1 | `no-change` | already names `R5` |
| 13 | same file → the UI-test plan, statistics and observations rows' `row_ran` statements | — | D2 | `no-change` | each states its own row |
| 14 | same file → **A user-review round's clarification digest.**, its lead, **What it reuses.** and **What it does.** | — | D1, D2 | `no-change` | states the digest row, which does not change |
| 15 | same file → that paragraph's **What an interrupted drive left.** | — | D1, D2 | `change` | Task 16 moves the run-summary sentences to the new paragraph |
| 16 | same file → that paragraph's **Where the engine session takes over.** | — | D2 | `change` | Task 16 |
| 17 | same file → **The phase table.** | — | D1 | `change` | Task 16 |
| 18 | same file → **Check 15.** | — | D1 | `change` | Task 16 |
| 19 | same file → the end-of-run record's bullet | — | D3 | `change` | Task 16 |
| 20 | same file → the clarification digest file's bullet | — | D1 | `no-change` | states the digest file alone |
| 21 | same file → the log's prefix list | — | D1, D3 | `change` | Task 16 |
| 22 | same file → **Check 11.** | — | D1, D2 | `change` | Task 16 |
| 23 | same file → the `--log` row of the command-line table | — | D1, D3 | `change` | Task 16 |
| 24 | same file → the exit-`0` row (*"on the `task` engine's `done`"*) | — | D3 | `change` | Task 16 |
| 25 | same file → the exit-`3` row | — | D3 | `no-change` | names the end-of-run step's park for either engine |
| 26 | `devscene-run-report/README.md` → `## The command line`, its three `write-round` mentions | — | D2 | `no-change` | states what the verb does and names no caller |
| 27 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D1, D2, D3 | `change` | Task 18 |
| 28 | same file → the `endOfRunChecks` row | — | D3 | `change` | Task 18 |
| 29 | same file → **What an `endOfRunChecks` entry's scripts must do.** | — | D3 | `change` | Task 18 |
| 30 | same file → how a failing check is fixed and committed, and the list of parks | — | D3 | `no-change` | true of a round too; Task 18 adds the round's note beside it |
| 31 | `docs/cli.md` → the write-protected scripts | — | D3 | `no-change` | the protection does not change |
| 32 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D1 | `change` | Task 18 |
| 33 | `docs/flow-graph-walker.md` → `### Phase D — the run-complete row` | — | D2 | `no-change` | dated record of the task run's step, which does not change |
| 34 | same file → `### The end-of-run checks — a step after the phase table` | — | D3 | `no-change` | dated record; Task 20's section supersedes that they are a task run's only |
| 35 | same file → `### The start of a user-review round`, the bullet **A round gets no end-of-run checks** | — | D3 | `no-change` | dated record; superseded by Task 20's section |
| 36 | same file → the two bullets naming `row_ran` in the round's UI-test plan and Run gates sections | — | D2 | `no-change` | dated records, each of its own row |
| 37 | same file → the round's Run gates, closing entries, closing observations and clarification digest sections, their `R5c` and hand-off mentions | — | D1, D2 | `no-change` | dated records; Task 20's section supersedes the hand-off at `R5` |
| 38 | same file → `### A user-review round's section of the run summary` | — | D1, D2 | `no-change` | dated record; superseded by Task 20's section where the driver runs |
| 39 | `docs/github-run-control.md` → *"the end-of-run `collect` job"* | — | D3 | `no-change` | names a workflow job, not the checks |
| 40 | `docs/instruction-files.md` → *"`R5s`, `R5o`, `R5c` and `R5` are steps no switch can turn off"* | — | D1 | `no-change` | still true |
| 41 | same file → **With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1, its observations step and its digest step.** | — | D1, D2 | `change` | Task 19 |
| 42 | same file → **The fork's override letters match …** | — | D2 | `no-change` | the letters do not change |
| 43 | `docs/remote-execution.md` → **The walker state.** | — | D1 | `change` | Task 19 |
| 44 | same file → the job's refused paths, `endOfRunChecks`' scripts among them | — | D3 | `no-change` | the refusal does not change |
| 45 | `docs/watcher.md` → step 7 of the opening list (*"on a task run"*) | — | D3 | `change` | Task 19 |
| 46 | same file → the `completed` row | — | D3 | `no-change` | names no engine and refers to step 7 |
| 47 | same file → the `paused` row | — | D3 | `change` | Task 19 |
| 48 | same file → the `commit-on-branch.sh` row | — | D3 | `no-change` | the artifact kind does not change |
| 49 | same file → the `flows/user_review_clarification_digest.graph.json` row | — | D1 | `no-change` | states that graph alone; Task 19 adds the new graph's row directly after it |
| 50 | same file → the `run-summary.sh` row | — | D2 | `change` | Task 19 |
| 51 | same file → **When a launch takes it.** and the off reasons after it | — | D3 | `no-change` | state a task run's readiness; a round is ready at every launch |
| 52 | same file → the task run's sequence paragraph | — | D2, D3 | `no-change` | the task run does not change |
| 53 | same file → the round sequence's step 1 | — | D1 | `change` | Task 19 |
| 54 | same file → step 6 (*"hands off at `R5d`"*) | — | D2 | `no-change` | still true |
| 55 | same file → step 8 (*"It hands off at `R5`."*) | — | D1, D2 | `change` | Task 19 |
| 56 | same file → step 9, the engine session's | — | D2 | `change` | Task 19 |
| 57 | same file → step 10 (*"The driver applies no `endOfRunChecks` to a round."*) | — | D3 | `change` | Task 19 |
| 58 | same file → the driver's exit-`3` row | — | D3 | `change` | Task 19 |
| 59 | `schemas/README.md` → the sentence listing the harness's graphs | — | D1 | `change` | Task 18 |
| 60 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`'s `description` | — | D1, D2 | `change` | Task 18 |
| 61 | same file → `endOfRunChecks`, the key and its `description` | — | D3 | `no-change` | says a run the run driver finishes, which now covers a round |
| 62 | `schemas/negative/README.md` and the two `schemas/negative/end-of-run-check-*.json` fixtures | — | D3 | `no-change` | the key's shape does not change |
| 63 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5 (the modified run summary) and step 7 (the list of overrides) | — | D1, D2 | `no-change` | binds a session that starts or finishes the round itself |
| 64 | `plugin/docs/AUTONOMOUS_FLOW.md` → the *"Unattended hands-on-review entry point"* row | — | D1 | `change` | Task 4 |
| 65 | same file → the *"Run summary file"* row | — | D2 | `no-change` | names the documents that own the file, which stay |
| 66 | same file → **6. The closing phase (Phase D).** | — | D2 | `change` | Task 4 |
| 67 | same file → `## Clarification digest` | — | D1 | `no-change` | states the digest alone |
| 68 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.2, §1.3's template, §1.5's fork table, §1.6's *"`R5` rides"* and §1.8 | — | D1, D2 | `no-change` | the template, the resolution rule, the session's own flip and the check do not change |
| 69 | same file → §1.4's **A round the run driver started** and §1.5's sentence on what the driver flips | — | D1 | `no-change` | read by a session, which always finds `R5` `[ ]`; the task run's `D` is not named there either |
| 70 | `plugin/instructions/clarification_digest_instructions.md` → the entry names | — | D1 | `no-change` | states the digest entry alone |
| 71 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → the list of commits, the round's section | — | D2 | `no-change` | states a session's commit |
| 72 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → *"Never append a pair of any other `user_review_fix_planning` origin"* | — | D1 | `change` | Task 4 |
| 73 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** | — | D1 | `change` | Task 4 |
| 74 | same file → `<commit_call>`, `## Per-run statistics / Done summary`, Overrides D, G, I, J, K, L and M, and **What this file does NOT redefine** | — | D1, D2 | `no-change` | bind a session that finishes the round itself, which does so as today |
