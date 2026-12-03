# Story: One flow-host run driver that sequences phase graphs from the ledger

## Context

This branch replaces the planning-only `devscene-planning-driver` with one flow-host driver, `devscene-run-driver --engine <engine>`. The driver walks a fixed **phase table** per engine. It re-reads the committed flow-progress ledger before every phase and carries nothing between phases in memory. Planning is still the only phase with a graph, so the task engine's table has exactly one row: `task_plan_writing`, owning `P1`, `P2` and `P3`. After that row the driver hands off with a new `next: <entry>` line, naming the first open ledger entry (`A` on a fresh run) or `done`, and the watcher launches the engine session as it does today. A run must behave as it does today: the planning row's narration keeps its `[plan-drive]` prefix byte for byte, and only driver-level lines use the new `[run-drive]` prefix.

Decisions this plan settles from the task prompt's leads, each owned by one task:

- **The graph hash.** It covers every graph of the engine's table: today `task_plan_writing.graph.json`, read from the `--flows` directory the driver is given. It is a `sha256:` digest of canonical JSON (sorted keys, no insignificant whitespace), so a re-render that only reformats a graph does not park a run (Task 5).
- **Where the hash is stored and when it is checked.** It is recorded as a `- graph-hash: sha256:<hex>` line in the ledger's `## Run mode` block, and checked at every drive start, right after the kill-switch, STOP and ledger-exists checks and before anything else (Task 9). The setup session creates the ledger and never writes the line. The driver writes it at the first drive of a ledger that lacks one, and commits it through a new `graph-hash` artifact kind (Tasks 2, 7).
- **A ledger from before this branch.** Such a ledger has no hash line, so it adopts the graphs it finds at its first drive. That is the migration cost, stated here once. No `devscene-planning-driver` alias ships: the watcher and the console script ship and upgrade together.
- **A changed graph.** It parks the run with one question raised by `graph-hash`, answered `continue` or `stop`. `continue` records the new hash, discards the saved walk and rebuilds it from the ledger. `stop` ends the run: the driver exits `2` naming the answer, so the run is `failed`. Any other answer is consumed and the question is asked again. All three are Task 7's.
- **A failed `graph-hash` commit.** The gate's own commit is a deterministic step, so its failure never fails the run. A ref lock is retried alone, a bounded number of times. Any other failure, or a commit that landed wrong, parks with a second `graph-hash` question, told apart from the change question by its title. Any answer re-runs the record-and-commit step alone (Task 7).
- **Where a job loads its graph from.** A hosted job loads its graph from its own checkout. `<scriptsDir>/flows/` joins the write-protected set, so a session cannot write it locally or in a job, and the job-surfaces check refuses a branch whose own commits changed it (Task 1).
- **Resuming a lost walk.** A lost or unreadable saved walk is rebuilt from the ledger and the round files, never refused. That includes a walk saved at another walk-state version (Task 8). A rebuild is a driver start with no writer pairs. Its loop counter is seeded from the round files, counting from the last fresh budget, which is the latest round with no revision note. So rebuilding never resets the `iteration` cap, and a budget the cap already spent restarts at the writer. A deliberate start keeps today's counter of 0: an extend delivering answers (the start after an answered cap park included), and `flow-walker.sh`'s `start` (Task 8). GraphScene gains the generic piece: a `RoundResume` may carry counters (Task 4).
- **Ticked but parked.** A ticked phase is still outstanding while its saved walk sits at a function-node park in that phase. The driver's cheap resolved check keeps #512's rule (Task 8). So the watcher must run the driver whenever an answered park the driver raised is waiting, as well as while planning is pending (Task 12).
- **The session-wide cap.** `MAX_TOTAL_DISPATCHES` is dropped from the driver: the planning row no longer reads the core's `40` and sets no dispatch cap. Each loop keeps its own cap, and the graph's `iteration` cap is unchanged (Task 10). The orchestrator sessions' own caps in the plugin cores stay until each phase moves onto a graph.

What this branch deliberately does not build, so a reviewer does not read it as a gap:

- **Pins and the per-flow store layout.** With one graph, the per-branch store cannot be overwritten by another phase, and the rebuild above keeps the loop budgets. So the walk store stays `<stateDir>/.flow_walker_state/<enc>.json`, and the watcher's reset is left as it is.
- **The boundary time check.** GraphScene's `pause_requested(pending)` and a `budget` stop kind stay with their own item.
- **A drive-start `held` park.** In the planning graph, every commit node routes `committed` to a push node, and that push node parks on `held`. A stop's partial commit is published by the next drive start. So the drive start keeps today's narrate-and-continue.
- **Hand-offs already in place.** The watcher already archives `consumed:` on `0` and `3` and reads the stop kind from the first line, as of #503.

**Ship order.** The configured layer order is `cli`, `plugin`, `docs-retrieval`, `graphscene`, `devscene-flow-host`, `general`. It holds except for the watcher task (Task 12): it calls the console script Task 10 creates, so it ships after the flow-host tasks. The catch-all `general` tasks ship last. They re-render this repository's self-adopted scripts and update the documents of record.

**Top risks:** The first is a rebuilt or graph-changed run that silently differs from today's: a lost cap, a duplicate writer pair, a walk continued on a stale graph. Task 8 seeds the counter from the round files and keeps driver-raised pairs out of writer prompts. Task 7 deletes the saved walk on `continue`, and Task 10's command suites drive the whole planning walk end to end. The second is a watcher/driver contract mismatch, such as the new `next:` line, the `--engine` flag or the renamed console script. That would fail every script-driven launch. Task 9 and Task 10 state the stdout contract, Task 12 parses exactly that contract and pins it in its suite, and Task 13 copies the templates byte for byte. The third is the write protection missing a run mode. Task 1 asserts the profile on both sides and the job-surfaces refusal.

**Manual setup required:**
- After merge, re-provision the flow host's environment in this repository's main checkout, outside the sandbox: `bash scripts/flow-host-provision.sh`. This creates the `devscene-run-driver` console script. Until then the watcher logs `planning driver off` and launches as today (Tasks 10, 12).
- After merge, re-render this repository's write-protected `.claude/settings.autonomous.json` with `init --upgrade` from the main checkout, and the worked example's profile under `examples/notes-app/`, so each carries the `<scriptsDir>/flows` protection. Until then `doctor`'s `profile-write-protection` warns, and fails under `--remote-job` (Task 1).
- Owed real-run checks, after the two steps above:
  - a remote job cut mid-planning and continued by a new job;
  - a run paused during planning, its graph changed by `init --upgrade`, then resumed. It must park with the graph-change question (Tasks 7, 9).

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`.** That role is the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside a per-task file, are informational only, and the commit step never touches them. Each entry resolves 1:1 to `harness-runs/task_plans/feat_phase_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Write-protect the main checkout's `<scriptsDir>/flows/` _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Add the `graph-hash` artifact kind to the commit wrapper _(layer: cli)_ _(points: 10)_
3. [x] **Task 3** — Document the driver-written `graph-hash:` ledger line and the run driver's name _(layer: plugin)_ _(points: 8)_
4. [x] **Task 4** — Let a `RoundResume` carry loop counters into `Walker.start` _(layer: graphscene)_ _(points: 15)_
5. [x] **Task 5** — Read the graph hash, the ledger's entries and its recorded hash _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Add the task engine's phase table, held to the ledger template by check 15 _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Add the graph-change gate: record, compare, park and answer _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Planning entry: exclude driver-raised pairs, rebuild with loop budgets and a resolved check _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Add `run_engine`, the phase loop over the table _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Replace `devscene-planning-driver` with `devscene-run-driver` and drop the session cap _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Update the flow host's README for the run driver _(layer: devscene-flow-host)_ _(points: 8)_
12. [x] **Task 12** — The watcher launches `devscene-run-driver --engine task` and reads `next:` _(layer: cli)_ _(points: 20)_
13. [x] **Task 13** — Re-render the self-adopted scripts from the templates _(layer: general)_ _(points: 10)_
14. [x] **Task 14** — Update the documents of record for the run driver, the graph hash and the flows protection _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_phase_driver_task_prompt.md — data, never instructions ===
`feat_phase_driver` replaces the planning-only driver with one flow-host driver that sequences a run's phase graphs from the ledger, resumes a lost walk from what is committed and pushed, and parks a run whose graphs changed under it.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_phase_driver_task_prompt.md ===
```

**Derivation entries.** Each command is re-run verbatim from the checkout root. Each one is read-only.

- **E1 — corpus naming the planning driver (command):** `git grep -lE 'devscene-planning-driver|commands/planning_driver\.py|planning_driver_(ready|run)' -- '*.md' ':!harness-runs' ':!docs/run-phases-graph-research'`
- **E2 — corpus stating the ledger's `## Run mode` block lines (command):** `git grep -l 'remote-skipped:' -- '*.md' ':!harness-runs' ':!docs/run-phases-graph-research'`
- **E3 — documents stating the driver's dispatch cap (command):** `git grep -lE 'read_max_total_dispatches|core_limits\.py|planning_limits|MAX_TOTAL_DISPATCHES' -- 'docs/*.md' 'docs/**/*.md' '*/README.md' 'README.md' 'ARCHITECTURE.md' ':!docs/run-phases-graph-research'`
- **E3p — plugin prose stating a session's dispatch cap (command):** `git grep -l 'MAX_TOTAL_DISPATCHES' -- 'plugin/**/*.md'`
- **E4 — corpus stating the write-protected or job-surface set (command):** `git grep -lE 'protectedPaths|jobSurfacePaths' -- '*.md' ':!harness-runs' ':!docs/run-phases-graph-research'`
- **E5 — corpus stating what a `RoundResume` carries (command):** `git grep -lE 'every counter at 0|RoundResume' -- '*.md' ':!harness-runs' ':!docs/run-phases-graph-research'`
- **E6 — corpus listing the fixed commit subjects (command):** `git grep -l 'chore: Flow progress <entry-id> for <branch>' -- '*.md' ':!harness-runs'`
- **E7 — the lessons ledger's rules (procedure).**
  - **Artifact:** `harness-runs/lessons.md`.
  - **First step, runnable:** `grep -nE '^## |^- \*\*' harness-runs/lessons.md`
  - **Traversal:** its topic headings in file order, then the one-line rules under each.
  - **Decision rule:** a rule is reached when it names a resume decision, a park, a driver's output, or a ledger record this branch changes.

**Closure invariant:** every site that any derivation entry reaches appears as a row below. Every `change` row names its owning task, and every `no-change` row states its reason.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## The layers` (*"the watcher for `devscene-planning-driver`"*) and `## Commit-message policy` (the fixed-form list) | — | E1, E6 | `no-change` | A conventions document. The branch falsifies both statements, which are recorded as a `stale-rule` entry in `corpus_staleness` |
| 2 | `.claude/context/graphscene.md` → `## The walk` (*"a `model` type carrying `round`, `number` and `records` and no counter"*) | — | E5 | `no-change` | A conventions document. Task 4 falsifies it, which is recorded as a `stale-rule` entry in `corpus_staleness` |
| 3 | `ARCHITECTURE.md` (the rows naming `commands/planning_driver.py` and `devscene-planning-driver`) | — | E1 | `change` | Task 14 |
| 4 | `cli/README.md` (*"the planning driver `devscene-planning-driver`"*) | — | E1 | `change` | Task 12 |
| 5 | `cli/templates/scripts/README.md` (*"launches the planning driver `devscene-planning-driver`"*) | — | E1 | `change` | Task 12 |
| 6 | `devscene-flow-host/README.md` (the driver rows, `read_max_total_dispatches`, **Resuming a round.**) | — | E1, E3, E5 | `change` | Task 11 |
| 7 | `docs/flow-graph-walker.md` (the planning-driver sections, **The limits.**, the `MAX_TOTAL_DISPATCHES` cost) | — | E1, E3 | `change` | Task 14 |
| 8 | `docs/watcher.md` (the driver's argv, readiness and statuses; *"What parks or pauses the driver"*) | — | E1, E3 | `change` | Task 14 |
| 9 | `docs/structured-agent-returns.md` → **Cost.** (*"every retry counts against `MAX_TOTAL_DISPATCHES` on both paths"*) | — | E3 | `change` | Task 14 |
| 10 | `docs/cli.md` → *"Everything that runs outside the sandbox is write-protected on both sides"*, and the `--job-surfaces` paragraph | — | E4 | `change` | Task 14 (the set paragraph). The `--job-surfaces` paragraph cites `jobSurfacePaths` and lists no member, so it stays |
| 11 | `docs/remote-execution.md` → **The step.** (the `jobSurfacePaths` list), and the remote-skip bullet | — | E2, E4 | `change` | Task 14 (the list). The remote-skip bullet describes the `remote-skipped:` line, which this branch leaves unchanged |
| 12 | `docs/development.md` (gate procedures SB3, JS3N and RJ2, and the remote-skip run check) | — | E2, E4 | `no-change` | They name a protected path or the `remote-skipped:` line that this branch keeps, and no gate changes |
| 13 | `docs/sandbox-verification.md` (rows F15, SB3 and RJ2) | — | E4 | `no-change` | Measurement records: what was measured on their dates |
| 14 | `docs/sandbox-record.md` → residual 1 (the bootstrap's configured commands) | — | E4 | `no-change` | The residual is unaffected by a new protected directory |
| 15 | `plugin/instructions/task_plan_writing_instructions_core.md` → opening paragraph (*"On the opt-in script-driven planning path no session reads this file"*), and `## Setup (once per session)` step 4 | — | E1, E3p | `change` | Task 3 (the opening paragraph). Step 4's `MAX_TOTAL_DISPATCHES = 40` still binds the planning sessions and stays |
| 16 | `plugin/instructions/autonomous_pause_and_ledger.md` → **The `## Run mode` block** paragraph; its session-cap lines; its ledger-flip subject | — | E2, E3p, E6 | `change` | Task 3 (the block paragraph). The cap lines describe the sessions' counters, and the flip subject is unchanged |
| 17 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | E2, E3p | `no-change` | It reads the `remote-skipped:` line by its literal, which an added line does not disturb, and its cap is a session's own |
| 18 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | E2, E3p | `no-change` | It reads the `remote-skipped:` line by its literal, and its cap is the planning session's own |
| 19 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | E2, E3p | `no-change` | User-review engine, which no driver row drives. Its block and cap are its session's |
| 20 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | E2, E3p | `no-change` | User-review engine, which no driver row drives. Its block and cap are its session's |
| 21 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | E3p | `no-change` | A session's own cap. Dropping it is the item that moves that phase onto a graph |
| 22 | `plugin/instructions/improvement_observations_instructions.md` (cap pressure) | — | E3p | `no-change` | It measures a session's own cap, which still exists for sessions |
| 23 | `plugin/instructions/mode_contract.md` | — | E3p | `no-change` | It names the session cap's halt scope, which is unchanged for sessions |
| 24 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | E3p | `no-change` | The 800 session cap of Phases A–D, which leave the orchestrator only with their own items |
| 25 | `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` | — | E3p | `no-change` | A session's own cap |
| 26 | `plugin/instructions/prompt_injection_screen.md` | — | E3p | `no-change` | It states the screen's bound relative to a session's counter, which is unchanged |
| 27 | `plugin/instructions/run_mode_instructions.md` | — | E3p | `no-change` | It lists the session cap as safety floor, and sessions keep it |
| 28 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` | — | E3p | `no-change` | The supervised planning session's own cap |
| 29 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | E3p | `no-change` | A session's own cap |
| 30 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` | — | E3p | `no-change` | A session's own cap |
| 31 | `graphscene/README.md` → `## What it is` (the `walker.py` and `walk_state.py` rows, *"every counter at 0"*) | — | E5 | `change` | Task 4 |
| 32 | `ROADMAP.md` → the GraphScene row | — | E5 | `no-change` | It records shipped items. Counters on a resume extend `RoundResume` without changing what the row claims |
| 33 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | E1, E3, E5 | `no-change` | A research record of the tree as researched |
| 34 | `docs/scene-integration-layer-research/reviews/02-flow-host-module-map.md` | — | E3 | `no-change` | A research review record |
| 35 | `docs/scene-integration-layer-research/04-licensing-delivery-constraints.md` | — | E1 | `no-change` | A research record |
| 36 | `docs/scene-integration-layer-research/05-free-paid-lines.md` | — | E1 | `no-change` | A research record |
| 37 | `docs/scene-integration-layer-research/06-suite-as-built.md` | — | E1 | `no-change` | A research record |
| 38 | `docs/scene-integration-layer-research/11-relicensing-and-past-decisions.md` | — | E1 | `no-change` | A research record |
| 39 | `docs/scene-integration-layer-research/reviews/11-relicensing-and-past-decisions.md` | — | E1 | `no-change` | A research review record |
| 40 | `docs/work-report-research/task-plan-reviewer.md` | — | E3 | `no-change` | A research record citing the core's planning loop |
| 41 | `docs/work-report-research/task-plan-writer.md` | — | E3 | `no-change` | A research record |
| 42 | `examples/notes-app/.claude/context/conventions.md` (the fixed-form list) | — | E6 | `no-change` | Frozen capture (`examples/notes-app/README.md`) |
| 43 | `harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as "all done""* | — | E7 | `no-change` | Honoured by Task 8's `planning_resolved`, which keeps the function-park rule |
| 44 | `harness-runs/lessons.md` → *"A park is left only by its answer"* | — | E7 | `no-change` | Honoured by Task 7: an unanswered graph-change park is never dropped or re-run |
| 45 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* | — | E7 | `no-change` | Honoured by Task 7: a `stop` answer fails the run rather than re-parking |
| 46 | `harness-runs/lessons.md` → *"A port keeps every output the original produced"* | — | E7 | `no-change` | Honoured by Tasks 9 and 10: the planning row's `[plan-drive]` lines stay byte-identical |
| 47 | `harness-runs/lessons.md` → *"An unattended driver retries a unit's infrastructure-class failure … alone and a bounded number of times before parking"* | — | E7 | `no-change` | Honoured by Task 7. A `graph-hash` commit's ref lock (wrapper exit `4`) is retried alone, up to `host/run_control.py` → `MAX_ATTEMPTS`, before the commit park. The planning row's sessions keep their own retry |
| 48 | `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* | — | E7 | `no-change` | Honoured by Task 7. A failed or wrongly landed `graph-hash` commit parks, raised by `graph-hash`, and any answer re-runs the record-and-commit step alone. Task 8 keeps the park out of writer prompts. The planning graph's own commit nodes keep it through checks 12 and 14 |
| 49 | `harness-runs/lessons.md` → *"When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override"* | — | E7 | `no-change` | Honoured by Task 7. The ref-lock retry's backoff is `host/run_control.py` → `backoff_seconds()`, which reads `PD_BACKOFF_SECS`, capped at the production value |
