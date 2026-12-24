# Story: Park a headless run whose commits change a workflow file until a person pushes them

## Context

A headless run whose unpushed commits change a file under the repository root's `.github/workflows/` cannot push them: the push guard sends no such commit. Today a push node of the run driver holds the push and parks. A later push of the same run is then refused and recorded, and the watcher marks the run `failed`. This story makes a local run park instead, wherever the driver meets the held push, stay parked, and continue once a person has pushed the commits by hand and answered. It covers the task run, the user-review round and the docs catalog run.

**The guard stays.** No task lets an unattended push send a workflow change. The existing hold, which prints the paths, pushes nothing and records nothing, is used in more places. A credential hit, or commits that cannot be scanned, still refuses, records and fails the run at once.

**A GitHub job does not park.** Nobody can push from a job's checkout, so the driver pushes there without the hold. The push is refused and recorded, and the run ends `failed` with the workflow files in its reason.

**A held push stops the drive as a kill at the same point would.** Every row can already be resumed after a kill between its commit and its recorded outcome, so no flow graph changes and no finished work is repeated. The park keeps every answered question the drive did not use.

**Ordinary runs do not change.** Whether unpushed commits touch a workflow file is first read from local refs. Only a hit leads to an extra push call or to the hold flag on a commit call, so a run without such a change makes the commits and pushes it makes today.

**Out of scope, from the task prompt:** pushes that fail for another reason, the watcher's engine session and the pushes an agent makes itself, flows started from a terminal, and any fallback for a run already under way.

**Ship order.** The tasks follow the configured layer order, with the catch-all layer last. The driver's stop is built before the places that raise it.

**Top risks:** A hand push made from the run's own copy leaves the main checkout's remote-tracking ref stale, so the answered run would park for ever; Task 1 refreshes that ref before it judges. A STOP or the kill switch over a finished ledger could end a held run as completed; Task 3 closes that in the watcher. A park that drops an answered question would strand the row that waits for it; Task 7 holds every unused answer, and Tasks 10 and 11 drive the resumes on every engine.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets in the per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_driver_unpushed_commits/task_<K>_plan.md`.

1. [x] **Task 1** — Refresh a stale remote ref before judging a push, and name the workflow files in the refusal _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Add `--hold-workflows` and `pushed: held` to the commit wrapper _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Keep a stopped driver's run from failing or completing over a held push in the watcher _(layer: cli)_ _(points: 20)_
4. [x] **Task 4** — Teach the conventions writer and `/devscene:branch-status` about a held workflow change _(layer: plugin)_ _(points: 10)_
5. [x] **Task 5** — Read unpushed workflow paths and hold a commit's push in a local run only _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Add the held-push check, its error and its park _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Stop the engine at a held push and park, pause or halt _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Raise the held push at a row's start and at each commit that pushes _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Check for a held push before and after the end-of-run checks _(layer: devscene-flow-host)_ _(points: 10)_
10. [ ] **Task 10** — Drive a task run through a held push, its park and its resume _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Drive a user-review round and a docs catalog run through a held push _(layer: devscene-flow-host)_ _(points: 15)_
12. [ ] **Task 12** — Describe the held push in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Copy the changed wrappers, library and watcher into `scripts/` _(layer: general)_ _(points: 5)_
14. [ ] **Task 14** — Document what a run does with a workflow change, locally and in a job _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what a run does with such a change, locally and in a job."*

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root: `git grep -nE "harness-push-refusals|supervised-only|push_held|hold-workflows|refused push|publish_landed|report_push|(changing|changes|change) a file under .\.github/workflows/|harness's push refuses|stopped: park|.held:. line|other than a park over a finished ledger|(closing steps|end-of-run checks) are still owed" -- "*.md" ":!harness-runs/**" ":!docs/**research**" ":!examples/**"`

**Closure invariant:** every line the command reaches lies in a site that appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/conventions-writer.md` → **The workflow-edit rule, in the document that owns `.github/workflows/`.** | — | `harness's push refuses` | `change` | Task 4 |
| 2 | `devscene-flow-host/README.md` → `## The layers` (the `host` row's list of names) | — | `publish_landed`, `report_push` | `change` | Task 12 |
| 3 | `devscene-flow-host/README.md` → **The per-entry loop.** | — | `push_held` | `no-change` | the loop's push node still parks at its own node |
| 4 | `devscene-flow-host/README.md` → `## The planning functions`, the `push_branch` row | — | `hold-workflows`, `push_held` | `change` | Task 12 |
| 5 | `devscene-flow-host/README.md` → **A function's result.** | — | `push_held` | `no-change` | a function node's own parks are unchanged |
| 6 | `devscene-flow-host/README.md` → **The drive start.** | — | `publish_landed` | `change` | Task 12 |
| 7 | `devscene-flow-host/README.md` → **Check 14.** | — | `push_held` | `no-change` | no graph changes, so the check is unchanged |
| 8 | `devscene-flow-host/README.md` → `## Where a planning walk enters` step 1 | — | `push_held` | `no-change` | the entry rule for an answered push node is unchanged |
| 9 | `docs/watcher.md` → `## 1. The loop in one page` step 7, **A refused push makes the run `failed`** | — | `harness-push-refusals` | `change` | Task 14 |
| 10 | `docs/watcher.md` → the status table's `failed` row | — | `refused push` | `no-change` | a refused push still ends the run `failed` |
| 11 | `docs/watcher.md` → `## 2. The scripts`, the `push-branch.sh` row | — | `hold-workflows` | `change` | Task 14, with the `commit-on-branch.sh` row beside it |
| 12 | `docs/remote-execution.md` → the table row on git printing `! [rejected]` | — | `refused push` | `no-change` | about a push the remote rejects, which this story leaves alone |
| 13 | `docs/remote-execution.md` → `### Upgrading`, **Workflow edits are supervised-only.** | — | `supervised-only` | `change` | Task 14 |
| 14 | `docs/remote-execution.md` → `## 11. Security`, **A refused push, and where it shows.** | — | `refused push` | `change` | Task 14 |
| 15 | `docs/remote-execution.md` → `## 11. Security`, the bullet opening *"Workflow edits are supervised-only"* | — | `supervised-only` | `change` | Task 14 |
| 16 | `docs/cli.md` → `### The sandbox block and the permission mode`, **The excluded rule's `:*` accepts any argument** | — | `harness-push-refusals` | `change` | Task 14 |
| 17 | `docs/github-issue-trigger.md` → **A task that edits `.github/workflows/*` cannot push that edit with the job's own token.** | — | `supervised-only` | `change` | Task 14 |
| 18 | `docs/github-issue-trigger.md` → **The adapter shape is *event → (branch, task text) → placement → dispatch*.** | — | `refused push` | `no-change` | a push race for a branch name, not a workflow change |
| 19 | `docs/github-run-control.md` → step 9, `DEVSCENE_GIT_TOKEN` | — | `supervised-only` | `change` | Task 14 |
| 20 | `docs/sandbox-record.md` → the paragraph opening *"`push-branch.sh` adds two steps"* | — | `changing a file under` | `no-change` | lists the checks the plain form runs, which still refuses |
| 21 | `docs/sandbox-record.md` → **`push-branch.sh`'s two added steps are derived from the code.** | — | `harness-push-refusals` | `no-change` | proposes probe rows for the plain form, which still records |
| 22 | `docs/flow-graph-walker.md` → **Changed 2026-12-02 (`feat_commit_push_tick`).** | — | `hold-workflows` | `no-change` | dated record of an earlier change |
| 23 | `docs/development.md` → the gate paragraph on `.claude/` under `cli/templates/` | — | `supervised-only` | `no-change` | about writing a dot-path, not a workflow file |
| 24 | `docs/development.md` → **Round 12 — 2026-10-09** | — | `refused push` | `no-change` | record of a past verification round |
| 25 | `docs/development.md` → roadmap item 35 | — | `supervised-only` | `no-change` | names a measurement still owed for a job, where the refusal stands |
| 26 | `.claude/context/conventions.md` → `## Workflow files` | — | `harness's push refuses` | `no-change` | a conventions document; its sentence "and the run fails" is no longer true of a local run, recorded in `corpus_staleness` |
| 27 | `devscene-flow-host/README.md` → `## Where a planning walk enters` step 2 | — | its list of origins that are not writer pairs, which Task 6 extends; the command does not reach it | `change` | Task 12 |
| 28 | `plugin/commands/branch-status.md` → the bullet on `pause_reason` `unfinished` | — | `closing steps are still owed`, `end-of-run checks are still owed` | `change` | Task 4 |
| 29 | `devscene-flow-host/README.md` → **How the run ends.** | — | `stopped: park` | `change` | Task 12 |
| 30 | `devscene-flow-host/README.md` → **The meta-reviewed variant.** | — | `held:` line | `no-change` | states when a review row's own park holds its answers, which is unchanged |
| 31 | `devscene-flow-host/README.md` → the paragraph opening *"`implement`'s `prohibited` goes to `advance`"* | — | `held:` line | `no-change` | a park still names each pair of an uncommitted unit |
| 32 | `devscene-flow-host/README.md` → `## The command line`, the exit-status table's row `3` | — | `held:` line | `change` | Task 12 |
| 33 | `devscene-flow-host/README.md` → `## The command line`, the paragraph opening *"The watcher launches it"* | — | `stopped: park`, `held:` line | `no-change` | the watcher maps the two lines as before, whatever raised the park |
| 34 | `docs/watcher.md` → the status table's `completed` row | — | `end-of-run checks are still owed` | `change` | Task 14 |
| 35 | `docs/watcher.md` → `### Script-driven planning`, **The sequence: the driver, then the engine session, in one launch subshell.** | — | `held:` line | `change` | Task 14 |
| 36 | `docs/watcher.md` → `### Script-driven planning`, step 8 of the docs catalog run's sequence | — | `closing steps are still owed` | `no-change` | a docs run's stop over a finished checklist keeps this cause, held commits or not |
| 37 | `docs/watcher.md` → `### Script-driven planning`, the exit table's row `3` | — | `stopped: park`, `held:` line | `change` | Task 14 |
| 38 | `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`, **Parking is the same shape, on a different file.** | — | `held:` line | `change` | Task 14 |
| 39 | `docs/flow-graph-walker.md` → **The hand-off.** | — | `stopped: park`, `held:` line | `no-change` | a dated record, marked superseded |
| 40 | `docs/flow-graph-walker.md` → `### A resume after an escalation park`, **Decision.** | — | `held:` line | `no-change` | about the walker's `held:` lines on a planning round, another output |
| 41 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row`, the bullet opening *"An answered escalation reaches its own unit's next implementer"* | — | `held:` line | `no-change` | a park before the unit's commit still names the pair |
| 42 | `docs/flow-graph-walker.md` → `### The end-of-run checks — a step after the phase table`, the bullet opening *"A finished ledger relaunches the driver"* | — | `other than a park over a finished ledger` | `change` | Task 14 |
| 43 | `plugin/instructions/task_plan_writing_instructions_core.md` → the **`action: binding`** bullet | — | `held:` line | `no-change` | about the walker's `held:` lines, which name plan gates |
| 44 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` → the `<escalate>` row | — | `held:` line | `no-change` | about the walker's `held:` lines, which name plan gates |
