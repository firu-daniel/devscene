# Story: One commit for the work and its ledger tick, and the push as its own node

## Context

This branch makes a phase's closing work and its flow-progress ledger tick land in **one** commit, and moves the push onto its own function node after each commit node, parking before a push the guard would refuse. It is the second piece of #504 (every phase of a headless run on graphs), after #508's function nodes, and like #508 it is proven on planning, the one phase that already runs on a graph. The research is `docs/run-phases-graph-research/03-commit-push-tick.md` and `docs/run-phases-graph-research/README.md` §4, §7.5–§7.7 and §12; its proposals are leads, and the task prompt's `## Decided (2026-12-01)` list is binding. GraphScene stays provider-neutral and flow-neutral: its one change is a generic static check on the existing `atomicWithPredecessor` flag. The commit, push and restore callables live in `devscene-flow-host/`, and every git effect they cause runs through a main-checkout shell wrapper, never through a `git` call the flow host spells against the run copy. The run copy's `.git/config` is sandbox-writable, and the planning driver runs unsandboxed.

**The wrapper contract the whole story rests on (Task 1).** `commit-on-branch.sh` gains `--flip <id>` on every front-end form except `--artifact ledger` and `--artifact ledger-flip`. After every existing refusal and after a unit's tick, the wrapper turns `- [ ] <id>.` into `- [x] <id>.` in `<stateDir>/flow_progress/<branch>_progress.md`, where `stateDir` and the branch come from the main checkout and never from an argument. It stages that ledger as an index-only path in the same commit, and restores it if the commit is refused. `[-]`, a missing entry, and on `--unit task` / `review_item` a readiness index that would keep another `[ ]`, are each an exit-1 refusal. The return block gains `ledger_flipped:`: the ticked line, `already-[x]: <line> — not flipped by this call`, or `none`. The wrapper also gains `--require-work` (exit 5 when a `task` / `review_item` stage set holds no work file) and a front-end exit 4 for the existing ref-lock case. `pushed:` splits into `yes`, `no`, `failed`, `gone` and `refused`. `refused` is reserved for push-branch.sh's refusal of the commits to send, the record-writing credential and workflow refusals. Every other non-fatal push line stays `failed`, so a run with no reachable remote still ends with its commits local, as `docs/cli.md` describes. No `flow progress` body line is written (decided 2026-12-01).

**The push and the hold (Task 2).** `push-branch.sh` keeps its guard, its record and its exit-0 contract. Its send set and workflow-path match move into one library helper, `hr_send_surface_var` in `harness-run-lib.sh`, replacing the inline `first_workflow_path` and `rev-list`. A new `--hold-workflows` flag holds, rather than refuses, a send set that changes a path under `.github/workflows/`. On a hold it prints one `holding the push` line and one `held workflow path:` line per path, writes no push-refusal record, and pushes nothing. The credential scan still runs first and still refuses with its record (decided: it is never pre-checked and never parks). The planning driver's push node always passes the flag. A session's `--push` never does, so the guard and the watcher's failure on a refusal record are unchanged for every other caller.

**The restore (Task 3).** The new `restore-run-copy.sh` runs only as the main checkout's copy aimed at a run copy, a clone of that main checkout. It restores tracked paths outside `<stateDir>/` to the branch tip and removes untracked, non-ignored files outside `<stateDir>/` one by one, through the library's run-copy git. It never acts on the main checkout or a linked worktree. **Settled here, as the task prompt leaves to planning:** the restore leaves everything under `<stateDir>/` alone, tracked or not. Planning's drafts, round files and revision notes are what `host/resume.py` → `round_resume` re-derives the round from. Restoring a revised story index to its last committed round while the next round's revision note stays on disk would re-review an unrevised plan. A remote job is covered by construction: it runs in a fresh checkout of the pushed branch, where the main checkout and the run copy are one directory, so there is nothing to restore and the script reports `restored: not a run copy`.

**The planning graph (Task 4) and its host (Tasks 9–13).** Convergence drops from up to four commits to two: `ui-test-plan --flip P2` and `task-plan --flip P3`. `P1` rides on the converged round's `plan-round --flip P1` commit, and only the `no_ui` path flips `P2` alone through `ledger-flip`. `flip_p1`, `flip_p2` and `flip_p3` go away. Each commit node is followed by its own `push_branch` node. The flagged commit nodes each keep exactly one unflagged predecessor, which GraphScene's new check 13 `atomic-one-predecessor` (Task 8) enforces. `commit_task_plan` loses its flag because three edges reach it. A commit node's results are:
- `committed`;
- `landed_wrong`, a park naming `commit_sha:`;
- `Failed("infra")` on exit 4, a bounded retry;
- `Failed("agent")`, a park.

A push node's results are `pushed` (a transient `failed` push adds an observation), `push_held` (a park naming the workflow paths and asking for a supervised hand push), `branch_gone` (a stop through `<escalate>`), and `Failed("agent")` on `refused`. Every park resumes at its own node, as #508's failed calls do (`host/call_failures.py`), and Task 12's core-agreement check 14 `function-park-resumes` holds that. Each drive first publishes: it runs the push callable, so a landed but unpushed commit goes out. Then, unless the saved walk sits at an answered function-node park, it runs the restore, and a restore that changed anything discards the saved walk so the ledger rebuilds the entry. A clean tree keeps today's entry rules, because the pin and rebuild-from-ledger rule belongs to the Driver-shape item.

**Terminal flows describe the same commits (Tasks 5–7).** The plugin's planning fork rides `P1`–`P3` on the same commits. §1.2 and §1.6 state the one-commit rule and the `--flip` form. Override G and the user-review forks keep their flips alone, because their closing commits are core or unit-loop commit points that become nodes with Phase A and with the user-review fix-plan item (the task prompt's "Not this branch's"). The "never escalated" sentences name the five `pushed:` values.

**Out of scope, from the task prompt.** These are not this branch's: the run driver, the phase sequence and the pin / rebuild-from-ledger resume rule; `pause_requested(pending)` and the boundary time check; `exclusive` commits and `--flip` on a wave's last member; the unit loop's commit and push nodes; the user-review fix-plan fork's Overrides 3, 5 and 6. The wrapper's `--require-work` ships with its tests and has no flow consumer until Phase A's unit-loop commit node. The owed real-run checks (a remote job cut between a work node and its commit node; a task editing `.github/workflows/`) go to the per-phase issues (README §12 item 9).

**Mid-branch state.** Tasks follow the configured layer order. From Task 4, which reshapes the shipped planning graph, until Task 11 binds its new functions, the flow-host suites that load that graph fail check 11 `function-bound`. From Task 11, which wires the drive start, until Task 13, the suites that drive planning end to end need the fake push and restore scripts Task 13 plants. No unit runs the suite, and Phase G's full run happens after Task 15.

**Top risks:**
- A flip that lands without its work, or work without its flip. Task 1 restores the ledger on every refused commit and refuses `[-]`, a missing entry and an index with another `[ ]`. Task 13 asserts, through a recording fake wrapper, that a converging drive makes exactly `ui-test-plan --flip P2` then `task-plan --flip P3`.
- A trust hole in the unsandboxed restore. Task 3 refuses every target but a clone of its own main checkout and runs git only through the library's run-copy helpers. Task 10 never calls `git` itself.
- Mislabelling a non-guard push failure as `refused`, which would park every run that has no reachable remote. Tasks 1 and 9 classify only the commits-to-send refusal as `refused`, and both have a test case for the no-URL line.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets in the per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_commit_push_tick/task_<K>_plan.md`. They are ordered bottom-up in the configured layer order (`cli`, `plugin`, `graphscene`, `devscene-flow-host`), with the catch-all `general` layer last.

1. [ ] **Task 1** — Add `--flip`, `ledger_flipped:`, `--require-work`, a ref-lock exit and split `pushed:` in the commit wrapper _(layer: cli)_ _(points: 20)_
2. [ ] **Task 2** — Share the send-set helper and add `--hold-workflows` to `push-branch.sh` _(layer: cli)_ _(points: 15)_
3. [ ] **Task 3** — Ship `restore-run-copy.sh`, restoring a run copy outside its state dir _(layer: cli)_ _(points: 20)_
4. [ ] **Task 4** — Reshape the planning graph: flips ride their commits, a push node follows each commit _(layer: cli)_ _(points: 10)_
5. [ ] **Task 5** — State the one-commit flip rule and the new exits in the ledger module and unit loop _(layer: plugin)_ _(points: 10)_
6. [ ] **Task 6** — Ride `P1`–`P3` on the planning fork's round, UI-test-plan and task-plan commits _(layer: plugin)_ _(points: 10)_
7. [ ] **Task 7** — Align Override G, commit points 9/16/18 and the push sentences with the new commits _(layer: plugin)_ _(points: 15)_
8. [ ] **Task 8** — Add GraphScene static check 13 `atomic-one-predecessor` _(layer: graphscene)_ _(points: 20)_
9. [ ] **Task 9** — Read the commit return block and add the push callable in the flow host _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Add the drive start: publish, then restore the run copy _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Bind the planning commit and push functions, their parks and the drive start _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Add core-agreement check 14 `function-park-resumes` and document the new functions _(layer: devscene-flow-host)_ _(points: 15)_
13. [ ] **Task 13** — Realign the flow-host suites that walk or drive the shipped planning graph _(layer: devscene-flow-host)_ _(points: 15)_
14. [ ] **Task 14** — Copy the changed wrappers, library and graph into the self-adopted `scripts/` _(layer: general)_ _(points: 10)_
15. [ ] **Task 15** — Wire the new static fixture and document the new commits, push and restore _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"**Change with it:** the planning graph and its `CORE_FOR_FLOW` row in `core_agreement.py`; in the plugin, `autonomous_pause_and_ledger.md` §1.2 / §1.6, Override G, the commit points 9, 16, 18 in `plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`, and the "never escalated" sentences, so terminal flows and the headless path describe the same commits."*

**Derivation entry C1: prose naming a flip call or a push result (command).** Re-run verbatim from the checkout root: `git grep -lE 'ledger-flip|pushed: (yes|no|failed)|never escalated' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`

**Derivation entry C2: prose naming the planning graph's nodes, the graph checks or the push guard's internals (command).** `git grep -lE 'round-fan-out|atomicWithPredecessor|commit_ui_test_plan|flip_p[123]|flip_ledger|first_workflow_path|commit_artifact|function-failure-resumes' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`

**Derivation entry C3: prose enumerating the shipped working-copy scripts, which `restore-run-copy.sh` joins (command).** `git grep -lE 'cleanup-merged-worktrees\.sh' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`

**Derivation entry C4: prose spelling the planning or unit commit calls (command).** `git grep -lE -- '--artifact (ui-test-plan|task-plan|plan-round)|--unit task' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`

**Derivation entry C5: prose quoting the commit wrapper's exit map, which gains exits 4 and 5 (command).** `git grep -lE '\*\*1 or 2\*\*|exits 1 \(a refusal or a git failure\) or 2|exit 1 \(a refusal or a git failure\), 2' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`

**Closure invariant:** every file any of C1–C5 lists appears as a row below, and a re-run lists no file outside the rows.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## Commit-message policy` ("the planning driver reaches the same table through `commit-on-branch.sh --artifact`") | — | C2, `commit_artifact` | `no-change` | A conventions document is never a plannable target. Its sentence stays true: the driver still commits through `--artifact` and `commit_artifact`. |
| 2 | `.claude/context/devscene-flow-host.md` → `## Errors` and `## What accompanies a new unit here` (the "A function node in a shipped graph" row) | — | C2, `function-failure-resumes` | `no-change` | Conventions document. Task 12's check 14 leaves the row naming only checks 11 and 12, so it is recorded in `corpus_staleness` (`stale-rule`). |
| 3 | `devscene-flow-host/README.md` (the `host` layer row; `PlanningFunctions` and `commit_artifact` paragraphs; the `flip_ledger` table row) | — | C1 `ledger-flip`; C2 `flip_p1`, `commit_artifact` | `change` | Task 12 |
| 4 | `docs/cli.md` → the `remote` check bullet ("every commit call prints `pushed: failed`") | — | C1, `pushed: failed` | `no-change` | A run with no reachable remote still prints `pushed: failed`. Task 1 reserves `refused` for the commits-to-send refusal. |
| 5 | `docs/development.md` (the static-check paragraph naming `round-fan-out`; the Linux-suite and Gate 15 lines naming `cleanup-merged-worktrees.sh`) | — | C2, `round-fan-out`; C3 | `change` | Task 15, for the static-check paragraph only. The C3 lines record measurements of other scripts. |
| 6 | `docs/flow-graph-walker.md` (the dated format notes naming `atomicWithPredecessor`) | — | C2 | `change` | Task 15 |
| 7 | `docs/scene-integration-layer-research/01-graphscene-comparison.md` ("A deeper static check") | — | C2, `round-fan-out` | `no-change` | A research record of what was compared on its date. |
| 8 | `docs/watcher.md` (the shipped-script table rows for `commit-on-branch.sh` and `push-branch.sh`; the working-copy git table) | — | C2, `commit_artifact`; C3 | `change` | Task 15 |
| 9 | `graphscene/README.md` (the `src/graphscene/engine/` row; **STOP and PAUSE.**) | — | C2, `round-fan-out`, `atomicWithPredecessor` | `change` | Task 8 |
| 10 | `ARCHITECTURE.md` (the guards-division paragraph) | — | C3 | `no-change` | It names the deny-listed scripts' policy split. `restore-run-copy.sh` is not deny-listed (Task 3 argues why). |
| 11 | `cli/templates/state-dir/autonomous_logs/README.md` | — | C3 | `no-change` | It describes the log directory's writers. The restore writes nothing there, and the driver narrates its line to the run log as before. |
| 12 | `docs/outer-loop-verification.md` | — | C3 | `no-change` | A dated verification record of the scripts measured then. |
| 13 | `docs/sandbox-record.md` (the watcher family's git calls in a sandbox-written copy) | — | C3 | `no-change` | A record of measured legs. The restore's trust argument goes in its own header (Task 3) and in `docs/watcher.md`'s table (Task 15). |
| 14 | `docs/sandbox-verification.md` | — | C3 | `no-change` | A measurement record. |
| 15 | `plugin/agents/task-plan-writer.md` → the plan-risk checklist's deny-listed basenames | — | C3 | `no-change` | `restore-run-copy.sh` is not deny-listed, so the quoted set is unchanged. |
| 16 | `plugin/commands/branch-user-review.md` → step 2 | — | C3 | `no-change` | It names the cleanup sweep for branch resolution, which is unrelated to the restore. |
| 17 | `plugin/docs/AUTONOMOUS_FLOW.md` (the "Working-copy lifecycle" row; the STOP "never escalated" sentence) | — | C1; C3 | `change` | Task 7, for the lifecycle row only. The C1 sentence is about STOP, not a push. |
| 18 | `plugin/hooks/README.md` → `## The deny list` | — | C3 | `no-change` | The restore script is not deny-listed. |
| 19 | `plugin/instructions/autonomous_pause_and_ledger.md` §1.2, §1.6 | — | C1, `ledger-flip` | `change` | Task 5 |
| 20 | `plugin/instructions/improvement_observations_instructions.md` ("`pushed: failed` is surfaced but never blocks") | — | C1 | `change` | Task 7 |
| 21 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`<commit_call>`; Override G; commit points 9, 16, 18; **Post-commit push.**) | — | C1; C4 | `change` | Task 7 |
| 22 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` (Overrides 3, 4, 5, 6) | — | C1; C4; C5 | `change` | Task 6 |
| 23 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` (Override 5's flips; Override 3's exit sentence) | — | C1; C5 | `no-change` | The task prompt puts this fork's Overrides 3, 5 and 6 under "Not this branch's": they become nodes with the user-review fix-plan item. Its `error:` line surfaces exit 4 as a refusal unchanged. |
| 24 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`<commit_call>` push bullet; the `ledger-flip` call; the `ui-test-plan` call) | — | C1; C4 | `change` | Task 7, for the push bullet only. Its `R3`–`R5` flips end unit loops, whose commit nodes come with Phase A. |
| 25 | `plugin/commands/branch-implement-plan-semi-autonomous.md` → Phase A | — | C4 | `no-change` | The semi-autonomous flow keeps no ledger and takes no `--flip`. |
| 26 | `plugin/instructions/dispatch_discipline_instructions.md` → `## Commit mechanics` (the exit map) | — | C5 | `change` | Task 5 |
| 27 | `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 5 ("**1 or 2**") | — | C5 | `change` | Task 5 |
