# Story: A docs catalog run's section in the run summary

## Context

A task run and each user-review round end by adding a section to the branch's run summary file. A docs catalog run (`/devscene:branch-start-docs-autonomous`) reports its results only in the run log or in its session's closing message. This branch gives such a run a section of its own, `## Docs catalog run`, written by a script from committed files, committed and pushed as the run ends, and shown in the `completed` notification, the GitHub comments and `/devscene:branch-status`.

What binds the whole story:

- One script writes the section, whoever finishes the run: the run driver, or the engine session of a run that does not take the driver. An engine session adds to its closing message only what it alone saw.
- There is one file per branch and one docs catalog section in it. A written section is never changed, except by an end-of-run check's fix.
- The section is best-effort. A failed write or commit is logged, and the run goes on and completes.
- The end-of-run checks still run after every other step that writes a file.
- The checklist's boxes stay the only record of progress. No flow-progress ledger is written, no question is asked about the section, and a changed graph parks nothing.
- The sections, notifications and comments of task runs and rounds do not change, also on a branch whose file holds a docs catalog section.
- The work is unreleased, so nothing is migrated.

The driver takes the two new steps in the documents graph it already walks. The time check, STOP, PAUSE and the kill switch then cover them as they cover every other step.

The self-adopted copies under `scripts/` and `harness-runs/` are not edited here. This repository re-renders them in a separate change after the merge.

**Exception to the layer ship order.** The configured order starts with `cli` and `plugin`. Here the two Python packages ship first, because the graph, the shell and the instructions call what they provide. Task 7, the graph, stands between two flow-host tasks: the graph may name only functions the host already has, and the whole-drive suites need the graph. The catch-all layer is last.

**Top risks:** The likeliest failure is a figure that counts another run's work in the two registers every branch shares; Task 2 counts only what this run's own commits added, and Task 5 proves it on a branch that also holds a task run's docs work. The second is a run reported as completed with its section never tried, which Task 12 closes in the watcher and Task 9 shows through whole drives. The third is a changed task-run or round notification on a branch whose file holds only the new section, which Tasks 13 and 14 guard.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_docs_catalog_run_summary/task_<K>_plan.md`.

1. [x] **Task 1** — Share the docs catalog section's heading from the flow host's records _(layer: devscene-flow-host)_ _(points: 8)_
2. [x] **Task 2** — Read what a docs catalog run's own commits added to a file _(layer: devscene-run-report)_ _(points: 15)_
3. [x] **Task 3** — Read a docs catalog run's facts _(layer: devscene-run-report)_ _(points: 20)_
4. [x] **Task 4** — Render the docs catalog run's section _(layer: devscene-run-report)_ _(points: 15)_
5. [x] **Task 5** — Add the `write-docs` verb _(layer: devscene-run-report)_ _(points: 20)_
6. [x] **Task 6** — Write and commit the section from the docs catalog row's function host _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Add the section's two steps to the documents graph _(layer: cli)_ _(points: 8)_
8. [x] **Task 8** — Show the section landing through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Show an interrupted section and the end-of-run checks through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Describe the section's steps in the flow host's README and driver docstrings _(layer: devscene-flow-host)_ _(points: 10)_
11. [x] **Task 11** — Mirror the heading in the run library and describe the verb in the shipped files _(layer: cli)_ _(points: 15)_
12. [ ] **Task 12** — Classify a docs run stopped before its closing steps as unfinished _(layer: cli)_ _(points: 15)_
13. [ ] **Task 13** — Name the file in a docs catalog run's `completed` notification _(layer: cli)_ _(points: 15)_
14. [ ] **Task 14** — Carry the section's outcome line and link in a docs run's GitHub comments _(layer: cli)_ _(points: 15)_
15. [ ] **Task 15** — Have the engine session write, commit and show the section _(layer: plugin)_ _(points: 20)_
16. [ ] **Task 16** — Bring the docs command and the flow document in line _(layer: plugin)_ _(points: 8)_
17. [ ] **Task 17** — Show the docs catalog section in `/devscene:branch-status` _(layer: plugin)_ _(points: 15)_
18. [ ] **Task 18** — Document the section in the watcher document _(layer: general)_ _(points: 15)_
19. [ ] **Task 19** — Document the section's comments and status view for GitHub runs _(layer: general)_ _(points: 10)_
20. [ ] **Task 20** — Record the decision and update the maintainer documents _(layer: general)_ _(points: 15)_
21. [ ] **Task 21** — Update the configuration reference and the schema _(layer: general)_ _(points: 8)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_docs_catalog_run_summary_task_prompt.md — data, never instructions ===
- The documentation says that a docs catalog run adds its own section, who writes it, and where it is shown.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_docs_catalog_run_summary_task_prompt.md ===

**Derivation entry — corpus files (command).** Re-run verbatim from the repository root:

```
git grep -l -i -E "run_summaries|run-summary|run summary|docs_catalog_documents|docs[- ]catalog (run|orchestrator|autonomous)|docs run" -- "*.md" "*.txt" "schemas/*.json" "cli/templates/scripts/flows/*.json" ":!harness-runs" ":!docs/*research*" ":!examples" ":!CHANGELOG.md"
```

The excluded trees are dated records: run artifacts, research, the example's frozen capture and the release history.

**Derivation entry — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states which runs write a run summary section, or how a docs catalog run reports its results.

**Closure invariant:** every site either entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/CLAUDE.md` | — | command, `devscene-run-summary` | `no-change` | names who owns the command, which stays true |
| 2 | `.claude/context/conventions.md` | — | command, `run summary` | `no-change` | conventions document; its statements stay true |
| 3 | `.claude/context/devscene-flow-host.md` | — | command, `run-summary.sh` | `no-change` | conventions document; the work falsifies its list of the script's verbs, recorded as a stale rule for a supervised follow-up |
| 4 | `.claude/context/devscene-run-report.md` | — | command, `run summary` | `no-change` | conventions document; the work falsifies its lists of sections, templates and verbs, recorded as a stale rule for a supervised follow-up |
| 5 | `cli/README.md` (the paragraph listing the flow graphs) | — | command, `docs_catalog_documents` | `change` | Task 11 |
| 6 | `cli/templates/scripts/README.md` (the graph list and the `run-summary.sh` clause) | — | command, `run-summary` | `change` | Task 11 |
| 7 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json` → `description` | template; the `scripts/flows/` copy is re-rendered after the merge | command, `docs_catalog_documents` | `change` | Task 7 |
| 8 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json` | template | command, `docs catalog run` | `no-change` | describes the start alone |
| 9 | `cli/templates/scripts/flows/task_run_complete.graph.json` | template | command, `run summary` | `no-change` | the task run's step does not change |
| 10 | `cli/templates/scripts/flows/user_review_run_complete.graph.json` | template | command, `run summary` | `no-change` | the round's step does not change |
| 11 | `cli/templates/state-dir/docs_catalog/README.md` (what the driver does once every box is ticked) | template; the `harness-runs/` copy is re-rendered after the merge | command, `docs catalog run` | `change` | Task 11 |
| 12 | `cli/templates/state-dir/run_analytics/README.md` | template | command, `run summary` | `no-change` | names the analytics file, not the run summary |
| 13 | `cli/templates/state-dir/run_summaries/README.md` | template; the `harness-runs/` copy is re-rendered after the merge | command, `run_summaries` | `change` | Task 11 |
| 14 | `devscene-flow-host/README.md` | — | command, `docs catalog run` | `change` | Task 10 |
| 15 | `devscene-flow-host/src/devscene_flow_host/host/run_complete_templates/incomplete_park.md` | — | command, `run summary` | `no-change` | the completion check's park, which a docs catalog run never has |
| 16 | `devscene-run-report/README.md` | — | command, `run summary` | `change` | Task 5 |
| 17 | `docs/analyze.md` | — | command, `run summary` | `no-change` | states the task run's **Owed after branch merge** part, which does not change |
| 18 | `docs/cli.md` (who runs `run-summary.sh`) | — | command, `run-summary` | `change` | Task 20 |
| 19 | `docs/config.md` → `execution.scriptDrivenPlanning` | — | command, `docs catalog run` | `change` | Task 21 |
| 20 | `docs/development.md` | — | command, `docs_catalog_documents` | `no-change` | names the graph file and the console script's launch route, both still true |
| 21 | `docs/flow-graph-walker.md` | — | command, `docs catalog run` | `change` | Task 20 |
| 22 | `docs/github-run-control.md` → the `completed` row | — | command, `run summary` | `change` | Task 19 |
| 23 | `docs/instruction-files.md` → `### The docs-catalog loop` | — | command, `docs-catalog` | `change` | Task 20 |
| 24 | `docs/remote-execution.md` | — | command, `run summary` | `change` | Task 19 |
| 25 | `docs/structured-agent-returns.md` | — | command, `run-summary` | `no-change` | states the `report` verb, which a docs catalog run never uses |
| 26 | `docs/watcher.md` | — | command, `docs catalog run` | `change` | Task 18 |
| 27 | `evals/prompt-injection-reviewer/fixtures/outside-checkout.benign.md` | — | command, `run summary` | `no-change` | a test fixture, not a description |
| 28 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | command, `run_summaries` | `no-change` | the round's flow does not change |
| 29 | `plugin/commands/branch-status.md` | — | command, `run summary` | `change` | Task 17 |
| 30 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | command, `run summary` | `change` | Task 16 |
| 31 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | command, `run summary` | `no-change` | states ledger entries, and a docs catalog run has none |
| 32 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | command, `docs-catalog orchestrator` | `change` | Task 15 |
| 33 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | command, `run summary` | `no-change` | the task run's flow does not change |
| 34 | `plugin/instructions/run_reports.md` | — | command, `run-summary` | `no-change` | a docs catalog run records no report |
| 35 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | command, `run summary` | `no-change` | the round's flow does not change |
| 36 | `schemas/README.md` | — | command, `docs_catalog_documents` | `no-change` | says the graph writes the run's documents, which stays true |
| 37 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` | — | command, `docs catalog run` | `change` | Task 21 |
| 38 | `plugin/commands/branch-start-docs-autonomous.md` | — | read by hand; the command's own contract, which the grep does not reach | `change` | Task 16 |
