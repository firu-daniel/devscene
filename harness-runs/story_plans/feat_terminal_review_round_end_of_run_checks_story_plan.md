# Story: A user-review round typed in a terminal ends with the configured checks

## Context

`/devscene:branch-start-user-review-fix-autonomous` is over once the round's section of the run summary is committed. The project's `endOfRunChecks` are not run, although a headless round and a task run typed in a terminal both end with them. This story lets a typed round go on from its last closing step to those checks and their fixes, by itself, and end only when they pass or none is configured.

**How it works.** Everything needed exists: the step that checks, fixes, commits and asks, and the code that runs it after a drive, in a checkout the user works in too. A typed round is the one flow that does not call it. No agent is started for the checks.

**What is a round's own.**

- A round has a number, and a newer review file can arrive at any time. Until now the older round counted as ended once its last commit was pushed. It must now stay at work until its checks have passed, across questions, interruptions and a change of route, so this has to be written down.
- A round's uncommitted closing files must be recognised as its own, or a refused commit would hold up every fix.
- An earlier run on the same branch can leave a half-made fix behind. Its record must not claim what the user changed during the round.

**What binds every task.**

- What the checks do, how they are configured and what a headless run does stay as they are.
- Docs catalog runs, typed task runs, a typed round up to its last closing step, and the supervised and semi-autonomous flows behave as before.
- The session still runs the interactive tests from its instructions.
- No graph file changes, because that would change the digest every running round has recorded.
- There is no fallback and no setting that keeps a round without the checks.
- Conventions documents are not edited.
- A test case is added only when it proves something no existing case does.

**One change beside the checks.** A call that only finishes an interrupted round no longer says that the round was already finished, since that would be untrue.

**Ship order.** The flow host ships before `cli`, the first configured layer, because every shipped text describes its finished behaviour.

**Top risks:** A newer review file could start its round while the older one's checks are still owed, or a finished round could hold a newer one up for good; Tasks 1 and 4 prevent both and Task 9 proves it through whole rounds. A change of the user's could be committed with a fix, which Tasks 2 and 3 prevent and Task 8 proves in both kinds of checkout. The two routes could come apart unnoticed, so Task 6 compares their fixes, commits and questions.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_end_of_run_checks/task_<K>_plan.md`.

1. [ ] **Task 1** — Record whether a round still owes its checks _(layer: devscene-flow-host)_ _(points: 15)_
2. [ ] **Task 2** — Let the end of a drive end a round _(layer: devscene-flow-host)_ _(points: 20)_
3. [ ] **Task 3** — Name a round's own leftovers for the checks _(layer: devscene-flow-host)_ _(points: 8)_
4. [ ] **Task 4** — Run the checks at the end of a typed round _(layer: devscene-flow-host)_ _(points: 20)_
5. [ ] **Task 5** — Prove what the calls print at a round's checks _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Hold a round's checks equal on both routes _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Prove interruptions, stops and changes of route at a round's checks _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Prove the user's changes survive a round's checks _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Prove that a newer review file waits for the checks _(layer: devscene-flow-host)_ _(points: 15)_
10. [ ] **Task 10** — Document a round's checks in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Correct the shipped scripts' texts _(layer: cli)_ _(points: 5)_
12. [ ] **Task 12** — Tell the session about a round's checks _(layer: plugin)_ _(points: 10)_
13. [ ] **Task 13** — Correct the plugin's flow documents _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Update the schema's text and this repository's copy of the script _(layer: general)_ _(points: 5)_
15. [ ] **Task 15** — Document a round's checks for the user _(layer: general)_ _(points: 20)_
16. [ ] **Task 16** — Update the configuration, watcher and maintainer references _(layer: general)_ _(points: 15)_
17. [ ] **Task 17** — Record the decisions _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Nothing in the repository's code, scripts, plugin files or documentation still says that a round typed in a terminal gets no end-of-run checks. Dated decision records keep their text, and a new entry says what it replaces."*

**Derivation entry A — files that name the end-of-run checks (command).** Re-run verbatim:

```
git grep -lE "[Ee]nd-of-run|endOfRunChecks" -- plugin docs cli/templates cli/src cli/README.md scripts schemas examples .claude harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md ROADMAP.md CONTRIBUTING.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md graphscene/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal, or name the record of an ended round (command).** Re-run verbatim:

```
git grep -lE "round,? (that is )?(typed|started) (in|from) (a|the) (terminal|one)|typed round|typed in a terminal|started from a terminal|ended_rounds|note_round_ended" -- plugin docs cli/templates cli/src cli/README.md scripts schemas examples .claude harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md ROADMAP.md CONTRIBUTING.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md graphscene/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — the session's files of a typed round (procedure).** Artifact: `plugin/commands/branch-start-user-review-fix-autonomous.md`. Traversal: its `## Steps` in order, then each instruction file a step has the session read. Decision rule: a file is a site when it says what the flow host does in the round or what the session shows at its end.

**Derivation entry D — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it says which runs get end-of-run checks or when a user-review round has ended.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry D reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 10 |
| 2 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 11 |
| 3 | `cli/src/config/model.ts` | — | A, B | `change` | Task 11, a comment |
| 4 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | C | `change` | Task 12 |
| 5 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 12, the clarification channel's list for a round |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 13 |
| 7 | `schemas/devscene.config.schema.json` | — | A, B | `change` | Task 14 |
| 8 | `scripts/flow-walker.sh` | self-adopted | A, B | `change` | Task 14 |
| 9 | `docs/cli.md` | — | A, B | `change` | Task 15 |
| 10 | `docs/config.md`, `docs/watcher.md`, `docs/instruction-files.md` | — | A, B | `change` | Task 16 |
| 11 | `docs/flow-graph-walker.md` | — | A, B | `change` | Task 17, a new dated section; older entries keep their text |
| 12 | `plugin/instructions/terminal_walk.md`, `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | C | `no-change` | the first names no flow's steps and already covers a question at the end; the second is the interactive tests |
| 13 | `plugin/commands/branch-start-plan-autonomous.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A | `no-change` | a task run |
| 14 | `plugin/commands/branch-status.md` | — | A | `no-change` | headless runs, in the watcher's own words |
| 15 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | B | `no-change` | the ledger's `remote-skipped:` line |
| 16 | `cli/README.md`, `cli/src/config/check.ts`, `cli/src/generators/writeProtection.ts`, `cli/src/remote/githubActions.ts` | — | A | `no-change` | the key's shape, the scripts' protection or a list of files; none says which runs get the checks |
| 17 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/commit-on-branch.sh`, and `harness-run-lib.sh`, `unit-commit-lib.sh` in `cli/templates/scripts/lib/` | template | A, B | `no-change` | headless runs, or the commit kind |
| 18 | `scripts/autonomous-watcher.sh`, `scripts/commit-on-branch.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh` | self-adopted | A, B | `no-change` | as row 17 |
| 19 | `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh`, `cli/templates/scripts/run-test-suite.sh` | template | B | `no-change` | the screen, the summary and the gates |
| 20 | `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh` | self-adopted | B | `no-change` | as row 19 |
| 21 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 22 | the four graphs of row 21 under `scripts/flows/` | self-adopted | B | `no-change` | as row 21 |
| 23 | `cli/templates/claude/settings.autonomous.json`, `examples/notes-app/.claude/settings.autonomous.json` | template and its rendered example | B | `no-change` | the unattended profile |
| 24 | `cli/templates/state-dir/README-root.md`, `cli/templates/state-dir/docs_catalog/README.md` | template | A, B | `no-change` | the statistics file, and a docs catalog run |
| 25 | `cli/templates/state-dir/clarification_digests/README.md`, and `flow_progress/README.md`, `improvement_observations/README.md`, `plan_revisions/README.md`, `run_summaries/README.md`, `scratch/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | each describes its own files up to `R5`, which does not change |
| 26 | `harness-runs/clarification_digests/README.md`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 25 |
| 27 | `docs/remote-execution.md`, `docs/github-run-control.md` | — | A, B | `no-change` | GitHub jobs, which are headless |
| 28 | `docs/development.md`, `docs/sandbox-verification.md`, `docs/converging-plan-reviews.md` | — | B | `no-change` | measurements, or the planning of a round |
| 29 | `schemas/negative/README.md`, `schemas/negative/end-of-run-check-script-outside-repository.json`, `schemas/negative/end-of-run-check-without-fix.json` | — | A | `no-change` | the key's shape |
| 30 | `devscene-run-report/README.md`, `ARCHITECTURE.md`, `ROADMAP.md` | — | B | `no-change` | who calls the summary script, and what a session is |
| 31 | `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentence of the second goes to `corpus_staleness` |
