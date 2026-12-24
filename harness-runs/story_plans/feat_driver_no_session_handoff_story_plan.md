# Story: The run driver finishes every run it starts

## Context

The run driver starts every headless task run and user-review round, but still gives some of them to an engine session partway: when the repository turned the sandbox off, when the docs step cannot continue, and when the ledger has an open interactive-test entry. That session finishes the run without the configured end-of-run checks. After this branch, a run the driver starts either finishes on the driver, parks with a question, or fails with the reason in its log.

Each case gets its own ending. With the sandbox off, the driver runs the gates itself. A docs phase found off asks a person, whose answer continues the run with the documents or without them. A committed target list that cannot be read closes the docs entry with its cause recorded. Open interactive tests are skipped. Any other open entry the driver has no row for fails the run.

Three constraints bind the whole branch. With the sandbox on, nothing a run wrote may run unsandboxed, and only the main checkout's own profile can say it is off. The watcher and its engine session stay as they are, so a launch whose driver is not ready still goes to a session. The flow graphs are unreleased, so nothing is kept for runs already under way.

The graphs ship first and the flow host follows, so the host's suites that load those graphs fail between the two. That is expected on this branch and ends with the host's own changes.

Many existing suites used one of the removed hand-offs only as a convenient place to stop a drive. They move to another stop, in changes of their own, so that each behaviour change stays small enough to review.

**Top risks:** The first is an unsandboxed gate run in a repository that did not ask for one, which Task 4 guards by acting only on the main checkout's launcher and asking it again on every start. The second is a park its answer cannot leave, which Task 10 guards by carrying both answers through to a finished run. The third is losing coverage while suites change where they stop, which Tasks 6, 8, 11 and 12 guard by changing expected stops only.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as the sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves to `harness-runs/task_plans/feat_driver_no_session_handoff/task_<K>_plan.md`.

1. [x] **Task 1** — Remove the session hand-off routes from the Run gates and docs graphs _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Update the shipped artifact READMEs for a driver that finishes its own runs _(layer: cli)_ _(points: 8)_
3. [x] **Task 3** — Describe the driver's own endings in the plugin's flow document _(layer: plugin)_ _(points: 8)_
4. [x] **Task 4** — Run a gate round unsandboxed when the launcher answers `in-session` _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Carry both Run gates rows to their end with the sandbox off _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Move the fix-planning, fixes and UI-test plan suites off the `RG` hand-off _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Skip an open interactive-test entry when a headless run starts _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Carry whole drives past an open interactive-test entry _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Settle a docs phase found off, and close the entry on an unreadable list _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Park the docs rows on a phase found off, and carry the answered run on _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Move the round's gates, statistics and end-of-run suites off the `R5d` hand-off _(layer: devscene-flow-host)_ _(points: 10)_
12. [x] **Task 12** — Move the docs-phase and round-start suites off a hand-off at an unowned entry _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Fail a run whose ledger has an open entry the driver does not run _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Make `next: done` the driver command's only hand-off _(layer: devscene-flow-host)_ _(points: 20)_
15. [x] **Task 15** — Bring the flow host's README in line with the driver's endings _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Copy the changed graphs into this repository's own `scripts/flows/` _(layer: general)_ _(points: 5)_
17. [ ] **Task 17** — Rewrite the watcher guide's driver sequence _(layer: general)_ _(points: 15)_
18. [ ] **Task 18** — Correct the remaining operator and maintainer documents _(layer: general)_ _(points: 15)_
19. [ ] **Task 19** — Record the decisions in the walker's decision document _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what the driver does in each case, and no longer says that it hands a run over to an engine session."*

**Derivation entry — passages on the hand-off (command).** Re-run verbatim from the repository root:

`git grep -lE '(driver|launcher|walk|drive)[^.]*(hands? (it |the run |a run )?(off|over)|handed (off|over|the run over)|engine session|in-session)|engine session[^.]*(driver|launcher|hand)' -- '*.md' ':(exclude)harness-runs' ':(exclude)examples' ':(exclude)evals' ':(exclude,glob)docs/*-research/**'`

**Derivation entry — statements that gates never run unsandboxed (command).** Re-run verbatim from the repository root:

`git grep -lE '(gate|Gate|session-written|run copy)[^.]*unsandboxed' -- '*.md' ':(exclude)harness-runs' ':(exclude)examples' ':(exclude)evals' ':(exclude,glob)docs/*-research/**'`

The exclusions are dated records and captures: run artifacts under `harness-runs/`, whose READMEs are re-rendered from `cli/templates/state-dir/` in a branch of their own; the frozen capture under `examples/`; evaluation transcripts under `evals/`; and research records under `docs/*-research/`.

**Closure invariant:** every file either entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `README.md` ("where it cannot start, or hands the run over") | — | hand-off entry | `change` | Task 18 |
| 2 | `ROADMAP.md` → row *Script-driven autonomous flow* | — | hand-off entry | `change` | Task 18 |
| 3 | `cli/templates/scripts/README.md` ("or handed the run over") | — | hand-off entry | `change` | Task 2 |
| 4 | `cli/templates/state-dir/clarification_digests/README.md` ("handed the run over with the step still open") | — | hand-off entry | `change` | Task 2 |
| 5 | `cli/templates/state-dir/docs_catalog/README.md` ("An engine session does this work instead when") | — | hand-off entry | `change` | Task 2 |
| 6 | `cli/templates/state-dir/flow_progress/README.md` ("After a driver that did start, an engine session continues") | — | hand-off entry | `change` | Task 2 |
| 7 | `cli/templates/state-dir/test_fix_plans/README.md` ("where the gate launcher could not run the gates sandboxed") | — | hand-off entry | `change` | Task 2 |
| 8 | `cli/templates/state-dir/improvement_observations/README.md` ("An engine session that still runs the closing step") | — | hand-off entry | `no-change` | describes what a session writes when it runs the step, which a launch whose driver could not start still does |
| 9 | `cli/templates/state-dir/run_summaries/README.md` ("called by the run driver or by the engine session") | — | hand-off entry | `no-change` | true of a launch whose driver could not start |
| 10 | `cli/templates/state-dir/ui_test_plans/README.md` ("at QA.0 where the driver could not start") | — | hand-off entry | `no-change` | names only a driver that could not start |
| 11 | `devscene-flow-host/README.md` | — | hand-off entry | `change` | Task 15 |
| 12 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | hand-off entry | `change` | Task 3 |
| 13 | `plugin/instructions/improvement_observations_instructions.md` ("This binds the engine session") | — | hand-off entry | `no-change` | says which writer the rule binds; it names no hand-off |
| 14 | `docs/watcher.md` | — | hand-off entry | `change` | Task 17 |
| 15 | `docs/config.md` → `endOfRunChecks`, `sandbox.optOut` | — | hand-off entry | `change` | Task 18 |
| 16 | `docs/cli.md` §6 ("never runs its gates unsandboxed") | — | unsandboxed entry | `change` | Task 18 |
| 17 | `docs/sandbox-record.md` → "All four entries are written on every host", residual 13 | — | both entries | `change` | Task 18 |
| 18 | `docs/remote-execution.md` → **5. The run.**, the paragraph on a job's driver | — | hand-off entry | `change` | Task 18 |
| 19 | `docs/instruction-files.md` → the *"On a headless round, the run driver runs"* bullets | — | hand-off entry | `change` | Task 18 |
| 20 | `docs/flow-graph-walker.md` | — | both entries | `change` | Task 19 |
| 21 | `docs/converging-plan-reviews.md` ("Where an engine session plans a user-review round's fixes") | — | hand-off entry | `no-change` | true of a launch whose driver could not start, and of a supervised flow |
| 22 | `docs/development.md` (Gate 12's launcher rows) | — | hand-off entry | `no-change` | records what the launcher answered on a host when a gate was measured; the launcher's answer does not change |
| 23 | `docs/sandbox-verification.md` | — | both entries | `no-change` | dated measurements and the ruling behind them; an excluded command still never runs session-written code unsandboxed |
