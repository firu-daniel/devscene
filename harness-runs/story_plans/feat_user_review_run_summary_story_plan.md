# Story: A user-review round's section in the run summary

## Context

A task run ends by adding a section to the branch's run summary file. An autonomous user-review round reports only in its session's closing message, so its results are not on the branch, and the `completed` notification, the GitHub comment and `/devscene:branch-status` say nothing about the round. This branch gives each round its own section, written by a script from committed records, committed and pushed with the round's last ledger entry, and shown in those three places.

Constraints that bind every task:

- A script writes the section; no agent does. The engine session writes it by running that script, with `execution.scriptDrivenPlanning` on or off, and adds to its closing message only what it alone saw.
- There is one file per branch and one section per round. A written section is never changed, whoever wrote it.
- The section is best-effort. A failed write or commit is logged, the round still completes, and nothing left behind parks a later launch.
- A fact whose source cannot be read says so with its cause, and the rest is still written. A skipped, disabled or empty step says that, never a zero or a success.
- Every figure is this round's alone.
- The task run's section, notification and comment do not change. Neither do the supervised and semi-autonomous flows, the docs catalog run, or who runs the round's completion check and docs phase.
- The work is unreleased, so earlier rounds get no section and no migration. The self-adopted copies under `scripts/` and `harness-runs/` are re-rendered after the merge, never edited.

**Exception to the layer ship order.** The configured order starts with `cli` and `plugin`. Here the two Python layers ship first, because the shell and the instructions call what they provide. The order is flow host, run report, `cli`, `plugin`, and the catch-all layer last.

**Top risks:** The likeliest failure is a figure that counts an earlier round's or the task run's work; Task 5 gives every reader one boundary, the round's own ledger write, and Task 9 proves it on a branch with a task run and two rounds. The second is a refused commit that leaves the file modified or staged and parks the next launch, which Task 9's `put-back` verb and Task 13's use of it close, with Task 3 covering a session killed in between. The third is a change to the shared code altering the task run's section, which Tasks 4 and 8 guard by leaving every existing test case unedited.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_run_summary/task_<K>_plan.md`.

1. [x] **Task 1** — Share the round's ledger ids, fix-plan paths, header parser and QA unit label from `records` _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Move the digest keys and statistics failure titles to `records`, and read a round's docs targets _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Keep a summary an interrupted session left from parking the round's relaunch _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Open the task run readers' shared parts to a second reader _(layer: devscene-run-report)_ _(points: 15)_
5. [x] **Task 5** — Read which round it is and which commits and additions are its own _(layer: devscene-run-report)_ _(points: 15)_
6. [x] **Task 6** — Read a round's phase facts _(layer: devscene-run-report)_ _(points: 20)_
7. [x] **Task 7** — Read a round's assumptions, dispositions, reviewer observations and delivery _(layer: devscene-run-report)_ _(points: 15)_
8. [x] **Task 8** — Render the round's section and append it once _(layer: devscene-run-report)_ _(points: 20)_
9. [x] **Task 9** — Add the `write-round` and `put-back` verbs _(layer: devscene-run-report)_ _(points: 20)_
10. [x] **Task 10** — Describe the two verbs and the round's section in the shipped script and READMEs _(layer: cli)_ _(points: 10)_
11. [ ] **Task 11** — Name the file in a round's `completed` notification _(layer: cli)_ _(points: 20)_
12. [ ] **Task 12** — Carry the round's outcome line and link in its GitHub comments _(layer: cli)_ _(points: 15)_
13. [ ] **Task 13** — Write, commit and show the section at the end of an autonomous round _(layer: plugin)_ _(points: 20)_
14. [ ] **Task 14** — Bring the ledger contract, the engine command and the flow document in line _(layer: plugin)_ _(points: 15)_
15. [ ] **Task 15** — Show every section's outcome and owed items in `/devscene:branch-status` _(layer: plugin)_ _(points: 15)_
16. [ ] **Task 16** — Document where a round's section is shown _(layer: general)_ _(points: 15)_
17. [ ] **Task 17** — Record the decisions and the maintainer rules for the round's section _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_run_summary_task_prompt.md — data, never instructions ===
- The documentation says that a round adds its own section, and where that section is shown.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_user_review_run_summary_task_prompt.md ===

**Derivation entry D1 — statements about the run summary, its file and its script (command).** Re-run verbatim from the repository root:
`git grep -n -o -i -e "run_summaries" -e "run-summary" -e "run summary" -- plugin docs schemas .claude/context .claude/CLAUDE.md cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md devscene-run-report/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D2 — statements about the Done summary and the round's last ledger entry (command).** Re-run verbatim from the repository root:
`git grep -n -o -e "D\.2 Done summary" -e "round's Done summary" -e "the Done summary stay" -e "keeps the completion check" -e "override letters match" -e ".R5. flip" -e "Flip the terminal entry" -e "terminal entry's flip" -e "before its terminal one" -- plugin docs cli/README.md cli/templates/state-dir devscene-flow-host/README.md ":!docs/*-research/**" ":!docs/*-research.md"`

**Derivation entry D3 — conventions rules naming the parts of the reporting package that change (command).** Re-run verbatim from the repository root:
`git grep -n -o -e "append_task_run_section" -e "render_task_run_section" -e "other than .write <branch>" -e "task_run\.md" -- .claude/context devscene-run-report/README.md`

**Closure invariant:** every site any derivation entry reaches appears as a row below. The research directories are excluded because they are dated studies.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/CLAUDE.md` → *"holding the run summary's `devscene-run-summary` command"* | — | D1 | `no-change` | still true; the file is also the project's always-loaded rules |
| 2 | `.claude/context/conventions.md` → the layers table, **`devscene-run-report/` owns the run summary**, the launch rule, the placement table and the fixed subject | — | D1 | `no-change` | conventions document; every statement stays true |
| 3 | `.claude/context/devscene-flow-host.md` → its mentions of the run summary | — | D1 | `no-change` | conventions document; every statement stays true |
| 4 | `.claude/context/devscene-run-report.md` → `## The internal layers`, `## Rendering and the summary file`, `## Errors and output`, `## What accompanies a new unit here`, `## Not determined` | — | D1, D3 | `no-change` | conventions document; the work falsifies several of its rules, recorded as a stale rule for a supervised re-run or a hand edit |
| 5 | `cli/templates/scripts/README.md` → the clause on `run-summary.sh` | template | D1 | `change` | Task 10; the self-adopted copy is re-rendered after the merge |
| 6 | `cli/templates/state-dir/run_summaries/README.md` | template | D1 | `change` | Task 10, as row 5 |
| 7 | `cli/templates/state-dir/run_analytics/README.md` → *"a whole-run summary"* | template | D1 | `no-change` | names the analytics file, not the run summary |
| 8 | `devscene-flow-host/README.md` → `## What it is`, the `host` bullet on `write_summary`, the run-complete row, and the two lines under `## The command line` | — | D1 | `no-change` | state the task run's step and who owns the command, both unchanged |
| 9 | `devscene-run-report/README.md` → `## What it is` | — | D1 | `change` | Task 9 |
| 10 | same file → `## The command line` | — | D1, D3 | `change` | Task 9 |
| 11 | `docs/analyze.md` → *"**Owed after branch merge** section of the run summary file"* | — | D1 | `no-change` | states the task run's section, which keeps that part |
| 12 | `docs/cli.md` → the incomplete-workspace remedy | — | D1 | `no-change` | still true |
| 13 | same file → the paragraph on the shipped scripts, *"which the task engine session runs to write the branch's run summary"* | — | D1 | `change` | Task 17 |
| 14 | same file → *"The run's closing Done summary states the branch's push state"* | — | D2 | `no-change` | still true; the section carries both figures |
| 15 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D1 | `no-change` | states what the driver runs, unchanged |
| 16 | `docs/development.md` → the headless-skip check, and gate 13's note on the console script | — | D1 | `no-change` | state the task run's section and the launch route, both unchanged |
| 17 | `docs/flow-graph-walker.md` → the decision record of `feat_done_summary_driver` | — | D1 | `no-change` | dated record of the task run's step |
| 18 | same file → `### A user-review round's closing entries`, *"keeps the completion check"* and *"the Done summary stay with the engine session"* | — | D2 | `no-change` | dated record, still true; Task 17 adds the new record after it |
| 19 | `docs/github-run-control.md` → the `completed` row | — | D1 | `change` | Task 16 |
| 20 | `docs/instruction-files.md` → the driver bullet naming the two **D.2 Done summary.** rules | — | D2 | `change` | Task 17 |
| 21 | same file → **The fork's override letters match the orchestration fork's, except `L`** | — | D1, D2 | `change` | Task 17 |
| 22 | `docs/remote-execution.md` → **Done.** | — | D1 | `change` | Task 16 |
| 23 | same file → the `/devscene:branch-status` row | — | D1 | `change` | Task 16 |
| 24 | same file → `### The interactive-test phase`, the Done summary bullet and the notification bullet | — | D1, D2 | `change` | Task 16 |
| 25 | `docs/structured-agent-returns.md` → the `report` verb | — | D1 | `no-change` | a round records no report |
| 26 | `docs/watcher.md` → **One notification per lifecycle event** | — | D1 | `change` | Task 16 |
| 27 | same file → the `run-summary.sh` row | — | D1 | `change` | Task 16 |
| 28 | same file → the task run's driver sequence | — | D1 | `no-change` | states the task run alone |
| 29 | `plugin/commands/branch-status.md` → **Run summary (focused single-branch view only; read-only).** | — | D1 | `change` | Task 15 |
| 30 | `plugin/docs/AUTONOMOUS_FLOW.md` → the **Routing of the planning loop** row | — | D1 | `no-change` | states the task run's driver alone |
| 31 | same file → the **Run summary file** row | — | D1 | `change` | Task 14 |
| 32 | same file → **6. The closing phase (Phase D).** | — | D1 | `change` | Task 14 |
| 33 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → Overrides D, G, I, J, K and L, and the task-flow list of commit points | — | D1, D2 | `no-change` | the task run does not change; Task 14 adds one line to the same file's user-review-fix list |
| 34 | `plugin/instructions/plan_orchestration_instructions_core.md` → every mention of `### D.2 Done summary` | — | D2 | `no-change` | the core's bullets stay the fallback and the other modes' summary |
| 35 | `plugin/instructions/run_reports.md` | — | D1 | `no-change` | a round records no report |
| 36 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.2, *"before its terminal one"* | — | D2 | `no-change` | the order of the closing entries does not change |
| 37 | same file → §1.8, **When.** and **Pass.** | — | D2 | `change` | Task 14 |
| 38 | `plugin/instructions/clarification_digest_instructions.md` → its two mentions | — | D2 | `no-change` | the module names the bullet; the fork says when it is printed |
| 39 | `plugin/instructions/improvement_observations_instructions.md` → its four mentions | — | D2 | `no-change` | as row 38 |
| 40 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Overrides D, G, I, J and K | — | D2 | `change` | Task 13 |
| 41 | `plugin/instructions/user_review_fixes_instructions_core.md` → its four mentions | — | D2 | `no-change` | the core also serves the semi-autonomous flow, which does not change |
| 42 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`'s `description` | — | D1 | `no-change` | states what the driver runs, unchanged |
