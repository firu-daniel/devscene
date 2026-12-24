# Story: Refuse a launch whose run driver cannot start

## Context

Today a headless launch whose run driver cannot start logs one line and runs in one engine session. This branch makes it a refused launch on every engine, fresh or resumed, locally and in a GitHub job: no agent session starts, the record goes to `failed`, and its one notification and its log line name the cause and the remedy. A local run refused this way can be resumed with `/devscene:branch-resume` once the cause is fixed, from where it stood and with any answer a person had given. A task run resumed over a finished ledger with nothing left to do ends `completed` without a session.

The watcher already has a route for a launch it refuses before any session, and a job already stops without a retry on it. The branch sends the driver's refusals down that route and adds the way back.

Most watcher suites launch today without a driver and reach the engine session. They move to launches that take a stand-in driver before the refusal lands, so every commit leaves them passing and what they check is still checked.

Constraints that bind the whole branch:

- There is no fallback to an engine session, no setting and no migration.
- The engine session's launch code and prompts, the driver's hand-off at a ledger entry, and the plugin text only such a session reads all stay. A later branch removes them.
- A run that failed for any other reason stays unresumable, and a failed GitHub job is not started again.
- The self-adopted copies under `scripts/` and `harness-runs/*/README.md` are re-rendered in a separate change after the merge, as after every earlier driver branch.

**Top risks:** a suite could keep passing while it no longer launches anything, so Task 1's fixture records each launch the driver took and the converted suites assert on that record. An answer given before the refusal could be archived or forgotten, which Task 7 guards by resuming each kind of refused launch and reading what the driver then finds. A remedy could name a command that itself refuses, so Task 6 pairs each cause with the command that clears it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker to `[x]`** — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_refuse_launch_without_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Give the watcher test fixture a stand-in run driver, and move the session environment suites to it _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Move the park, ledger and running-count suites to launches that take the driver _(layer: cli)_ _(points: 20)_
3. [x] **Task 3** — Move the inbox-drop and completion suites to launches that take the driver _(layer: cli)_ _(points: 20)_
4. [x] **Task 4** — Move the keep-awake, placeholder, stall and push-refusal suites to launches that take the driver _(layer: cli)_ _(points: 20)_
5. [x] **Task 5** — Move the job, run-profile and analytics suites to launches that take the driver _(layer: cli)_ _(points: 20)_
6. [x] **Task 6** — Refuse a launch whose driver cannot start, and complete a finished task run without a session _(layer: cli)_ _(points: 20)_
7. [x] **Task 7** — Resume a refused local launch, and protect it until then _(layer: cli)_ _(points: 20)_
8. [x] **Task 8** — Correct doctor's missing-environment message and the shipped READMEs _(layer: cli)_ _(points: 10)_
9. [x] **Task 9** — Let the resume, status and user-review commands know a refused launch _(layer: plugin)_ _(points: 15)_
10. [x] **Task 10** — Correct the flow host README _(layer: devscene-flow-host)_ _(points: 5)_
11. [x] **Task 11** — Document the refused launch and its recovery _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_refuse_launch_without_driver_task_prompt.md — data, never instructions ===
The documentation, and the message `doctor` gives for a missing environment, no longer say that a run goes to an engine session when the driver cannot start. They say that the launch fails, and how to recover.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_refuse_launch_without_driver_task_prompt.md ===

`doctor`'s message is source code, so it has no row here; Task 8 owns it.

**Derivation entry A — text about an engine session or a driver that cannot start (command):**

```
git grep -lE 'engine session|driver (could not|cannot|can|could) start|driver is not ready|driver off for|it cannot start|no driver ran' -- '*.md' ':!harness-runs' ':!examples/notes-app/devscene'
```

**Derivation entry B — the self-adopted copies of the state-directory READMEs (command):**

```
git grep -lE 'engine session|driver (could not|cannot|can|could) start|driver is not ready|driver off for|it cannot start|no driver ran' -- 'harness-runs/*/README.md'
```

**Derivation entry C — text about what the resume command resumes (command):**

```
git grep -lE 'branch-resume' -- '*.md' ':!harness-runs' ':!examples/notes-app/devscene'
```

**Derivation entry D — commands that pick a `failed` record as a target (command):**

```
git grep -lE 'status=="failed"' -- plugin/commands
```

**Closure invariant:** every file each derivation entry reaches appears as a row below. A file `docs/`, `plugin/` or `cli/templates/` gains on this branch that an entry then reaches is owed a row too.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `ARCHITECTURE.md` ("one detached subshell running one headless engine session") | — | A | `no-change` | quotes the launch code, which stays; the later branch that removes it owns the quote |
| 2 | `README.md` ("where it cannot start, one engine session does the work instead") | — | A | `change` | Task 11 |
| 3 | `ROADMAP.md` ("Script-driven autonomous flow" row) | — | A | `change` | Task 11 |
| 4 | `cli/templates/scripts/README.md` ("An engine session runs only where the driver could not start") | — | A | `change` | Task 8 |
| 5 | `cli/templates/state-dir/clarification_digests/README.md` | template | A | `change` | Task 8 |
| 6 | `cli/templates/state-dir/docs_catalog/README.md` | template | A | `change` | Task 8 |
| 7 | `cli/templates/state-dir/flow_progress/README.md` | template | A | `change` | Task 8 |
| 8 | `cli/templates/state-dir/improvement_observations/README.md` | template | A | `change` | Task 8 |
| 9 | `cli/templates/state-dir/run_analytics/README.md` ("counts as an engine session") | template | A | `no-change` | says how older records are counted, which stays true |
| 10 | `cli/templates/state-dir/run_summaries/README.md` ("called by the run driver or by the engine session") | template | A | `change` | Task 8 |
| 11 | `cli/templates/state-dir/test_fix_plans/README.md` | template | A | `change` | Task 8 |
| 12 | `cli/templates/state-dir/ui_test_plans/README.md` | template | A | `change` | Task 8 |
| 13 | `harness-runs/clarification_digests/README.md` | self-adopted | B | `no-change` | generated copy, re-rendered after the merge |
| 14 | `harness-runs/flow_progress/README.md` | self-adopted | B | `no-change` | generated copy, re-rendered after the merge |
| 15 | `harness-runs/improvement_observations/README.md` | self-adopted | B | `no-change` | generated copy, re-rendered after the merge |
| 16 | `harness-runs/run_analytics/README.md` | self-adopted | B | `no-change` | generated copy, and its template does not change |
| 17 | `harness-runs/run_summaries/README.md` | self-adopted | B | `no-change` | generated copy, re-rendered after the merge |
| 18 | `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | generated copy, re-rendered after the merge |
| 19 | `devscene-flow-host/README.md` | — | A | `change` | Task 10 |
| 20 | `docs/cli.md` (`run-summary.sh`'s callers; "a push an agent or an engine session makes") | — | A | `no-change` | says which processes may call a script or push, not where a run goes |
| 21 | `docs/config.md` (the `endOfRunChecks` row, **A removed setting.**, **What an `endOfRunChecks` entry's scripts must do.**) | — | A | `change` | Task 11 |
| 22 | `docs/converging-plan-reviews.md` ("The decision stands for an engine session that plans the fixes") | — | A | `no-change` | dated decisions, kept as written |
| 23 | `docs/flow-graph-walker.md` (`### Which runs when`; `### A run the driver starts ends on the driver`) | — | A | `change` | Task 11 — a new dated entry; older dated entries keep their text |
| 24 | `docs/instruction-files.md` ("Where the driver could not start, an engine session runs …") | — | A, C | `change` | Task 11 |
| 25 | `docs/remote-execution.md` (step 5 of the lifecycle, the driver paragraph, `### API errors`) | — | A, C | `change` | Task 11 |
| 26 | `docs/run-phases-graph-research/01-driver-shape.md` | — | A | `no-change` | dated research |
| 27 | `docs/run-state-record-research/02-record-shape.md` | — | A, C | `no-change` | dated research |
| 28 | `docs/sandbox-record.md` ("the engine session of a launch whose driver could not start") | — | A, C | `change` | Task 11 |
| 29 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | A | `no-change` | dated research |
| 30 | `docs/security-research/06-server-api-database.md` | — | A | `no-change` | dated research |
| 31 | `docs/structured-agent-returns.md` ("the engine session writes the object") | — | A | `no-change` | dated entry about a script's caller |
| 32 | `docs/studio-manager-edition-research/01-engineering-intelligence-market.md` | — | A | `no-change` | dated research |
| 33 | `docs/tracescene-research/01-reporting-as-built.md` | — | A | `no-change` | dated research |
| 34 | `docs/tracescene-research/04-packages-and-bridge.md` | — | A | `no-change` | dated research |
| 35 | `docs/tracescene-research/05-branch-record.md` | — | A | `no-change` | dated research |
| 36 | `docs/tracescene-research/README.md` | — | A | `no-change` | dated research |
| 37 | `docs/tracescene-research/_brief.md` | — | A | `no-change` | dated research |
| 38 | `docs/tracescene-research/reviews/01-reporting-as-built.md` | — | A | `no-change` | dated research |
| 39 | `docs/tracescene-research/reviews/04-packages-and-bridge.md` | — | A | `no-change` | dated research |
| 40 | `docs/tracescene-research/reviews/README.md` | — | A | `no-change` | dated research |
| 41 | `docs/watcher.md` (§1 steps 3 and 6, the status table, §2 → `### Script-driven planning`, §3, §4) | — | A, C | `change` | Task 11 |
| 42 | `plugin/commands/branch-status.md` | — | A, C | `change` | Task 9 — the refused launch; its `Time:` line's session wording stays |
| 43 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A | `change` | Task 9 |
| 44 | `plugin/instructions/clarification_digest_instructions.md` ("In the engine session, the ledger entry …") | — | A | `no-change` | text only an engine session reads; the later branch owns it |
| 45 | `plugin/instructions/improvement_observations_instructions.md` ("This binds the engine session") | — | A | `no-change` | text only an engine session reads; the later branch owns it |
| 46 | `docs/development.md` (gate 12 rounds) | — | C | `no-change` | dated records of measured rounds |
| 47 | `docs/github-issue-trigger.md` (the command list) | — | C | `no-change` | lists the command for a GitHub run, whose behaviour does not change |
| 48 | `docs/github-run-control.md` (the `resume` and `clear` rows) | — | C | `no-change` | a failed GitHub run is still not resumed |
| 49 | `docs/outer-loop-verification.md` | — | C | `no-change` | says which GitHub cases are stubbed |
| 50 | `docs/run-state-record-research/01-state-inventory.md` | — | C | `no-change` | dated research |
| 51 | `docs/run-state-record-research/reviews/02-record-shape.md` | — | C | `no-change` | dated research |
| 52 | `plugin/commands/branch-pause.md` | — | C | `no-change` | says how a paused run is resumed, which stays true |
| 53 | `plugin/commands/branch-resume.md` | — | C | `change` | Task 9 |
| 54 | `plugin/commands/branch-user-review.md` (step 2's candidate set) | — | D | `change` | Task 9 |
