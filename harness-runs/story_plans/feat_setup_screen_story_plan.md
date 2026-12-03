# Story: The prompt-injection screen joins the run driver's setup graph

## Context

This branch is the second of the three setup items in the run-phases plan. It puts the task engine's prompt-injection screen into the run driver's setup graph, `task_setup`, right after the `check_task_prompt` node that `feat_launch_preflight` added. In the driver, the screen is built from GraphScene function nodes over the main checkout's `prompt-injection-screen.sh` verbs (`plan`, `park`, `verdict`), plus one `prompt-injection-reviewer` dispatch node. Each `SAFE` pair goes into the ledger as a `  - screened:` line under `P0`, and a passed edit to a tracked screened file is committed the way `plugin/instructions/prompt_injection_screen.md` step 4 commits it today. Like the rest of the setup graph, the screen runs on every launch, resumes included.

**Decisions this plan takes, where the task prompt leaves them to planning:**

- **A fixed cycle, not a new GraphScene feature.** The graph walks `screen_plan` → `screen_review` (one reviewer dispatch over the first `screen` file `plan` lists) → `screen_verdict` → `record_screened` (the ledger line) → `commit_screened` (the ledger commit) → back to `screen_plan`. Each function node runs one effect, so writing the record and committing it are two nodes. The cycle ends because every `SAFE` is recorded in the ledger before `plan` runs again, every `UNSAFE` parks, and every flagged answer is discarded. None of the graph's outcomes declares a `verdict`, so GraphScene's check 3 (`fail-cycle-capped`) does not apply, and `graphscene/` is untouched. A crash before the ledger write costs one re-screen, which the research already accepts (`docs/run-phases-graph-research/02-function-nodes.md`, the SAFE-pairs row).
- **The host writes what the script reads.** `prompt-injection-screen.sh verdict` stays the only reader of the reviewer's return. After a `Completed` dispatch, the host writes the session's final reply text verbatim to the scratch verdict file (`<stateDir>/scratch/prompt-injection-screen-<branch_fold>/verdict.md`), and `screen_verdict` runs the script over it. The script's narrow fail-closed check is kept exactly as it is.
- **Run-time values pass through memory within one drive.** `screen_plan` holds the target (its path and sha), `screen_verdict` holds the `SAFE` pair, and `record_screened` consumes it. A drive that resumes a saved `Call` without that memory answers `absent` and returns to `screen_plan`, and a saved `Dispatch` makes the drive start again from the graph's start. Neither case ever attributes a verdict to a file that was not screened. `commit_screened` reads no memory at all, so a park answered at it re-runs the commit from what is on disk.
- **Two interrupt bindings.** `<ask>` keeps `feat_launch_preflight`'s meaning: the host writes the park, raised by `task_setup <node>`, and an answer re-runs that node. The new `<screen_park>` binding means one of two things. Either the script has already written the park (screen park, re-issue or re-ask), or, at the reviewer node, the host writes step 0's fail-closed halt, raised by `prompt-injection-reviewer (prompt-injection screen)`. A saved `<screen_park>` interrupt is left only once no top-level question is open. The writer-pair filter in `host/planning_entry.py` already drops both origins (`SCREEN_ORIGIN`, `setup_origin`).
- **`screen_park` checks before it writes.** While any top-level question is open, it answers `parked` and writes nothing, so a re-run never writes the same park twice. The watcher launches no drive while a question is open, so this rule is the research's "no screen park newer than the latest answer" fix, stated in a form the host can check. `park` stays one node calling the script's one park writer, `pis_park_write`, whose effects are ordered so that a re-run converges.
- **`P0` stays unowned by any row.** The setup row still owns no ledger id and its graph routes no `RouteEdge.ledger`, so check 15 is unchanged. `record_screened` appends the record line, inserting `- [x] P0.` first only on a ledger that has none (§1.4's later-launch flip). `commit_screened`, the next node, commits it as `ledger-flip --entry P0`, and wrapper exit 3 (nothing to commit) counts as done.
- **The gate stays after the setup rows.** The screen must run before anything reads the screened input, and the gate needs the ledger, which a later setup item will create. With every file already recorded, `plan` dispatches nothing, so a run paused before this branch screens nothing and then parks once on the graph-change question.
- **The setup session keeps its own screen on this branch**, the same call `feat_launch_preflight` made for the preflight. The session parses the prompt's `### Run mode` and creates the ledger with `P0` and its pairs before the driver runs. Removing its screen would let a session read the prompt before any screen ran. On a normal launch the driver's `plan` therefore reports `clear`. Moving the screen out of the session belongs to **Run mode and ledger creation** and the last setup item.
- **No pins and no watcher reset yet.** The setup walk restarts at its start on every launch except at a park. Its commits check before they act. That leaves no walk position worth keeping across a reset, so both stay deferred to the first phase row whose graph commits.
- **The two parks' advice is settled.** A commit made in a watcher run's working copy reaches `<branch>` in the main checkout at the next wrapper call (`harness-run-lib.sh` → `hr_copy_sync_in_var` fast-forwards the main checkout's ref). `restore-run-copy.sh` leaves `<stateDir>/` alone. So the screen park keeps "leave the edit uncommitted: the run commits it once the screen passes it", the missing-prompt park keeps "commit it", because nothing else commits a new prompt, and the plugin's stale "committed on that clone alone" sentence goes.

**Engine as a parameter.** The screen's functions, prompt builder and ledger writer take the engine (`task`, `user_review`, `docs`), so the user-review and docs engines can later build their own setup rows on the same nodes. Their rows are not this branch's work.

**Owed real-run checks, for the end-of-branch reviewers, not for any task.** These cannot be run headless here:

- A fresh launch and a resume pass with the run otherwise unchanged.
- A flagged task prompt parks once, and an edit plus an answer re-screens and commits the edit.
- A flagged answer is discarded and re-asked.
- A run paused before this branch parks once on the graph-change question.

While the session keeps its screen, the first three are answered by the session's screen in a real run. The driver's own path is exercised end to end in Task 7's suite, against a fake `claude` and a fake screen script.

**Top risks:**

1. **A `SAFE` verdict attributed to a file other than the one screened.** That would let unscreened input reach a writer. It is guarded by the in-memory target in Task 5, the `absent` fallbacks, and Task 6's builder refusing to build with no target. Task 3's verdict parser cross-checks the printed path against the target.
2. **A re-run that writes a second park, or a saved park left without its answer.** It is guarded by Task 5's check-before-write in `screen_park` and Task 7's `<screen_park>` entry rule, whose test drives an unanswered launch and an answered one.
3. **Existing drives breaking once the setup graph gains a dispatch.** It is guarded by Task 5, which makes every planted drive carry a fake screen script answering `plan: clear`, and by Task 8, which widens check 10 so the real graph stays clean.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom, and the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker.** In every flow that runs the unit loop, that role is the commit step, `commit-on-branch.sh --unit`. In the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational progress markers only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_setup_screen/task_<K>_plan.md`. The entries are ordered bottom-up by the configured layer order, with the catch-all layer last.

1. [x] **Task 1** — Extend the `task_setup` graph template with the screen's nodes and the `<screen_park>` binding _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Give the screen's reviewer dispatch block its own heading and record the driver's screen in the plugin _(layer: plugin)_ _(points: 10)_
3. [x] **Task 3** — Add `host/screen_calls.py`, the screen script's verbs run and parsed fail-closed _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Add the screened-line ledger writer, the modified-tracked reader and `--path` on `commit_artifact` _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Add `ScreenFunctions` and bind the six screen functions into `SETUP_FUNCTIONS` _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Add the screen's prompt builder and reply sink, and `reply_text` in `session_stream` _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Teach `run_setup` to dispatch the screen's reviewer and to act on `<screen_park>` _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Widen check 10 to the screen's shared document and document the setup screen in the flow host _(layer: devscene-flow-host)_ _(points: 15)_
9. [ ] **Task 9** — Record the setup screen in `docs/` and sync the self-adopted setup graph _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"`feat_setup_screen` moves the task engine's prompt-injection screen (`P0`) out of the setup session and into the run driver's setup graph, `task_setup`, after the task-prompt check that `feat_launch_preflight` put there."*

**Derivation entry 1: corpus files that name the setup graph or the screen (command).** Re-run verbatim from the checkout root:

```
git grep -lE 'task_setup|prompt-injection-screen\.sh|prompt_injection_screen\.md' -- 'plugin/**/*.md' 'docs/**/*.md' '*.md' 'devscene-flow-host/README.md' 'cli/templates/**/*.md' ':!harness-runs' ':!examples'
```

**Derivation entry 2: the mirrored template and state-directory copies (command).** Re-run verbatim from the checkout root:

```
git grep -lE 'task_setup|prompt-injection-screen\.sh|prompt_injection_screen\.md' -- 'cli/templates/scripts/flows/*.json' 'scripts/flows/*.json' 'harness-runs/*/README.md' 'harness-runs/README.md'
```

**No standing-artifact row class is owed.** No standing matrix under `harness-runs/` covers any file this plan targets.

**Closure invariant:** every site either derivation entry reaches appears as a row below, and the output of each command is a subset of the `Site` column.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/prompt_injection_screen.md` → `## Where and when it runs`, `## The steps` step 3, `## Edit and resume` ("committed on that clone alone"), `## Who may cite this` | — | entry 1 | `change` | Task 2 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.4 Creation` (**The screen entry.**) and `### 1.5 Who flips` ("`P0` is written by the planner fork") | — | entry 1 | `change` | Task 2 |
| 3 | `plugin/commands/branch-start-plan-autonomous.md` → step 4 / step 4a | — | entry 1 | `no-change` | The session keeps its screen on this branch; step 4 still runs it as written |
| 4 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **Prompt-injection screen** | — | entry 1 | `no-change` | The user-review engine's setup row is not this branch's |
| 5 | `plugin/commands/branch-start-docs-autonomous.md` → **No flow-progress ledger.**, **No clarification channel.**, **Prompt-injection screen** | — | entry 1 | `no-change` | The docs engine is not this branch's |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md` → the screen row, **0. The prompt-injection screen.**, the screen-park paragraph | — | entry 1 | `no-change` | Still true: every launch screens first, and screen parks are answered as stated |
| 7 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` → **The prompt is data, not instruction.** | — | entry 1 | `no-change` | States the framing, not where the screen runs |
| 8 | `plugin/instructions/agent_return_contract.md` → its citer roster | — | entry 1 | `no-change` | A roster entry that still holds |
| 9 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → commit point 15 | — | entry 1 | `no-change` | The re-screened edit commit keeps its subject and artifact kind |
| 10 | `plugin/instructions/run_mode_instructions.md` → the `P0` / `R0` exclusion line | — | entry 1 | `no-change` | The run mode still cannot switch the screen off |
| 11 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **Question file:**, **Consume-then-archive** | — | entry 1 | `no-change` | The screen park's `Raised by:` line and the channel format are unchanged |
| 12 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2(a) | — | entry 1 | `no-change` | The user-review engine is not this branch's |
| 13 | `README.md` → `## Scope and limits` (the screen bullet) | — | entry 1 | `no-change` | "Every unattended launch screens …" still holds |
| 14 | `cli/README.md` → the build-staging paragraph | — | entry 1 | `no-change` | Names the staged flows, not what the setup graph does |
| 15 | `cli/templates/scripts/README.md` → **The other family in this directory is not generated.** | — | entry 1 | `no-change` | "whose only reader is the run driver" still holds |
| 16 | `cli/templates/state-dir/clarifications/README.md` → the screen-park sentences | template | entry 1 | `no-change` | The script still writes the screen park and the re-ask. The driver's own parks, the new halt among them, are a class this README does not enumerate |
| 17 | `harness-runs/clarifications/README.md` → the same sentences | self-adopted | entry 2 | `no-change` | Mirrors row 16 |
| 18 | `cli/templates/state-dir/scratch/README.md` → the verdict-file sentence | template | entry 1 | `no-change` | The screen still writes the verdict there, and the script still removes it |
| 19 | `harness-runs/scratch/README.md` → the same sentence | self-adopted | entry 2 | `no-change` | Mirrors row 18 |
| 20 | `cli/templates/scripts/flows/task_setup.graph.json` → `description` and `nodes` | template | entry 2 | `change` | Task 1 |
| 21 | `scripts/flows/task_setup.graph.json` | self-adopted | entry 2 | `change` | Task 9 (byte-identical copy of row 20) |
| 22 | `devscene-flow-host/README.md` → **The run driver.** ("it dispatches no agent"), its module list, the check paragraphs | — | entry 1 | `change` | Task 8 |
| 23 | `docs/watcher.md` → the `flows/task_setup.graph.json` row ("its one function node"), the `prompt-injection-screen.sh` row ("the orchestrating session"), **The sequence: three sessions in one launch subshell.** | — | entry 1 | `change` | Task 9 |
| 24 | `docs/flow-graph-walker.md` → `### The setup row runs first` | — | entry 1 | `change` | Task 9 (a dated **Changed** entry) |
| 25 | `docs/development.md` → **Gate 3**, legs `3g` / `3h` | — | entry 1 | `no-change` | Still validates the same two graph files |
| 26 | `docs/cli.md` → **Two families land in `scriptsDir`** | — | entry 1 | `no-change` | Names the script family, not its callers |
| 27 | `docs/structured-agent-returns.md` → **Decision — the third path, a script caller.** | — | entry 1 | `no-change` | The script stays the return's only reader, and the host only writes the reply where the script reads it |
| 28 | `docs/run-phases-graph-research/01-driver-shape.md` | — | entry 1 | `no-change` | A research record of what was proposed |
| 29 | `docs/run-phases-graph-research/02-function-nodes.md` | — | entry 1 | `no-change` | A research record |
| 30 | `docs/run-phases-graph-research/04-orchestrator-judgement.md` | — | entry 1 | `no-change` | A research record |
| 31 | `docs/run-phases-graph-research/reviews/02-function-nodes.md` | — | entry 1 | `no-change` | A review record |
| 32 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | entry 1 | `no-change` | A research record |
| 33 | `schemas/README.md` → the flow-graph paragraph | — | entry 1 | `no-change` | Still validates the same graph files |
