# Story: Remove the task prompt's run mode from every flow

## Context

This branch removes the task prompt's `### Run mode` section as an input to any flow. After it lands, what a run skips comes only from what the person launching it controls: `devscene.config.json` → `phases.*`, and the remote job's `remote-skipped:` line, which the launch prompt's remote-job clause sets. The task prompt goes back to being task data only. Nothing in it can switch a reviewer off. The architecture review is therefore always on: no `phases.architecture` switch is added (task prompt, `## Decided`).

**What goes.**
- `plugin/instructions/run_mode_instructions.md`, and every pointer to it.
- Every `grep -nE '^#+ *Run mode'` read point, in every engine command, core and fork.
- Every "Gate — re-read the run mode" paragraph.
- Every `📌 Run mode: …` disclosure line, and the Done-summary arms worded "skipped by run mode".
- The planning graph's three `run_mode_skips_*` predicates and their skip entries.
- The host's `run_mode_skips_<id>` predicate pattern. The host keeps `phase_<p>_off` and gains `ledger_<p1|p2|p3>_skipped` (Task 19, below).
- The walker's `--skipped` flag, end to end: the core's walker forms, `flow-walker.sh`'s usage header, `devscene-flow-walker`'s argument table, `open_walker`'s keyword, and every test that passes it.
- The ledger readers `read_run_mode` and `read_run_mode_entries`, with their types.
- The run driver's `📌 Run mode:` hand-off line.
- `devscene-flow-host/tests/core_agreement.py` check 4 `run-mode-id-known`, which reads the deleted contract. The number stays retired: checks 11 and 12 are cited by number elsewhere.
- The prompt-injection screen's `run-mode-abuse` check id. Its subject, a `### Run mode` section that switches phases off, no longer exists. Whatever such a section asks for is still graded by `authority-claim`, `harness-weakening` and `pressure`.

The run-phases plan's fixed-format run-mode parse, its pre-launch warning and its `- entry: supervised` key were never built, so no code is removed for them. Task 18 marks them superseded in the research synthesis that planning sessions copy answers from.

**What stays, and why.**
- **The ledger block keeps its `## Run mode` heading.** Under it, a ledger this branch writes carries:
  - `- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>   (from devscene.config.json, read at this write; an unset flag is false)`
  - `- remote-skipped: <phase ids this run's execution environment cannot run — today only qa — comma-separated, or none>   (from the launch prompt's remote-job clause, read at this write; none for a local run)`
  - the run driver's own `- graph-hash:` line.
  
  It drops the `Source:` line, `- skipped:` and `- ignored:`.

  The heading is a wire. `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` (`write_graph_hash`) raises a `RecordError` on a ledger without it, and `records/ledger.py` (`read_recorded_graph_hash`) scopes the graph-hash line to it. Renaming it would turn every paused ledger into a fault at its next drive start. The task prompt's owed check is that a paused run resumes with its skips intact.
- **A ledger written before this branch is read, never repaired.** Its leftover `Source:`, `- skipped:` and `- ignored:` lines are ignored by every reader. Its `[-]` entries stay resolved, because seeding is the only act that resolves a `[-]` (`plugin/instructions/autonomous_pause_and_ledger.md` §1.5). That is how a paused run keeps its skips. A leftover `- skipped: architecture` line no longer skips the planning loop's architecture gate. That is the decided behaviour: a run executes every phase config allows.
- **A resumed planning walk honours a `P2` its ledger already holds `[-]`.** A pre-branch run-mode `qa` skip seeded `- [-] P2.` even with `phases.qa` `true`. The walk must never route such a `P2` to its two flip points, `commit_ui_test_plan` (`--flip P2`) and `flip_p2_no_ui`, because `commit-on-branch.sh` refuses to flip a `[-]` entry ("a skipped entry is never flipped"), and each node's `error` edge would re-run the same refused commit forever.
  - The route chosen is a ledger-backed skip in the graph. Task 19 teaches the predicate host `ledger_<p1|p2|p3>_skipped`: true when the ledger marks that planning entry `[-]`, false otherwise or when no ledger exists. It ships first, as the contract.
  - Task 1 adds `ledger_p2_skipped` to `ui_writer`'s skips, after `phase_qa_off`, routing to `commit_task_plan` with report `ui_test seeded-skipped`. Its suite plants `- [-] P2.` beside the legacy block lines with `qa: true` and pins the walk reaching `commit_task_plan` with no P2 flip.
  - Task 4 states the seeded `P2` as the UI-test loop's third terminal state in the core. Task 13 keeps the pattern while removing the run-mode one. Task 14 narrates `seeded-skipped` as `ui_test: skipped — P2 was seeded [-] when the ledger was created`.
  - This reads the ledger's **planning marks**, which seeding wrote, and never its run-mode lines. So it restores no read of task data.
- **Disclosure.** Each skipped phase still shows its reason through the provenance arms that already exist:
  - the `phases.*` arms in the cores' Done summaries;
  - the remote-job arm in the autonomous forks' overrides;
  - the walker's `skip: <node> skipped` and the `qa-phase-off` UI-test variant in the planning hand-off.
  
  A `[-]` entry that neither `phases.*` nor `remote-skipped:` explains can only come from an older ledger. It gets one generic arm, "skipped — seeded `[-]` at ledger creation", with the ledger as its authority (Tasks 6 and 8). The run driver's hand-off reports it as `ui_test: skipped — P2 was seeded [-] when the ledger was created` (Task 14).
- **Test plants of a pre-branch ledger are left alone.** Several suites plant `## Run mode` / `- skipped: none` while testing something else, for example `cli/test/helpers/watcher.mjs`, `cli/test/ledger-phases.test.mjs` and the flow host's run-driver suites. Each still plants a ledger every reader accepts, so they are not targets. Only the suites that assert run-mode behaviour change.
- **No warning for a leftover `### Run mode` section.** The task prompt left this open, and this plan does not build one. Every skip a run takes is disclosed with its provenance, so a run that skipped nothing says so. A new scan of the prompt would put back a read of task data at setup, which is exactly what this branch removes.

**Ordering.** Tasks run in the configured layer order — `cli`, `plugin`, `devscene-flow-host`, then `general` last — with two exceptions: Task 19, explained here, and Task 10, explained below.
- **Task 19 (`devscene-flow-host`) ships first, ahead of every `cli` task.** It adds the host's `ledger_<entry>_skipped` pattern, the contract Task 1's graph consumes. A graph naming a predicate the host cannot answer refuses the walk, so the producer lands before its consumer (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`). Its file number is 19 because it was added in revision. Its readiness position, first, is its ship order.
- The `cli` tasks run next: their walker tests stop passing `--skipped` and stop asking the graph for run-mode skips while the host still accepts both.
- The `plugin` tasks remove every pointer to the run-mode contract. Task 9 then deletes it.
- The `devscene-flow-host` tasks then remove the host's half from the outside in, so no module loses an import before its last caller stops using it: the command line (Task 11), the core-agreement check and the test callers of `open_walker(…, skipped=…)` (Task 12), the predicate host (Task 13), the hand-off line (Task 14), and the ledger readers (Task 15).
- The `general` tasks re-copy the self-adopted files and update the documents of record.

**Task 10 is the other exception to layer order** (`cli` after `plugin`), and it carries a harness conflict this plan cannot resolve.
- `cli/test/untrusted-input-corpus.test.mjs` pins every carrier of the untrusted-input rule pointer, `plugin/instructions/run_mode_instructions.md` among them. It is registered in `devscene.config.json` → `treeGuards` over `plugin/**/*.md`.
- Task 9 (`plugin`) deletes that file and its roster entry, so Task 9's guard run fails naming the deleted path. `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 7 grades that failure as Task 9's own.
- Task 9 cannot fix it without leaving its layer, so the loop should be expected to stop at Task 9 with a blocker until Task 10 lands.
- The other order fails the same way, in Task 10's own run. `feat_prompt_injection_reviewer` met the same conflict (its Tasks 8 and 19) and resolved it the same way.
- The resolution is a maintainer decision on the harness, listed under **Manual setup required**. No task file tells an implementer to grade that failure differently.

Task 10 also carries the screen script's half of the `run-mode-abuse` retirement. `cli/test/prompt-injection-verdict.test.mjs` holds `PI_CHECK_IDS` equal to the screener's `## The checks` table, so the script can drop the id only after Task 9 drops the row. That test is not a tree guard, so it does not block Task 9.

**Top risks:**
1. **A reader left behind.** A sentence still greps the prompt for `### Run mode`, still emits a `📌 Run mode:` line, or still expects `- skipped:`. Tasks 4–9 each close with a sweep over their own files, Task 9 sweeps all of `plugin/`, and the scope register below enumerates every corpus site.
2. **A paused run that stops resuming.** Keeping the heading is the guard. Task 15 adds a case pinning that a pre-branch block with `- skipped: architecture` and `- ignored:` lines still yields its graph hash and its `[-]` entries. Task 1 pins the walker's side, including a seeded `- [-] P2.` with `qa` on reaching `commit_task_plan` with no P2 flip, and Task 19 pins the host's answer.
3. **The cross-layer guard conflict at Task 9.** It is surfaced above rather than hidden in a task file.

**Manual setup required:**
- **Before the implementation loop reaches Task 9, decide the harness conflict above.** Either change the harness, for example letting a plan name the later task in another layer that owns a selected guard's repair, or run Tasks 9 and 10 attended, back to back. Depends on: Tasks 9 and 10.
- **After this lands on `dev`, run the task prompt's three owed real-run checks:**
  - with `phases.*` off, a fresh launch seeds the same `[-]` entries as before;
  - a prompt that still carries a `### Run mode` section runs every phase that config allows;
  - a run paused before this branch resumes after it with its `[-]` entries intact.
  
  Merging this branch changes `scripts/flows/task_plan_writing.graph.json`, so a driven run in flight raises a graph-change park at its next drive start. Answering `continue` is the route through it. Depends on: Tasks 19, 1, 3, 13, 15 and 17.
- **Update the run-phases plan's issue (#504) on GitHub.** Drop the fixed-format run-mode parse, its pre-launch warning and the `- entry: supervised` key, matching Task 18's supersession note. Depends on: Task 18.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom.

**Only the committing role flips a marker to `[x]`:**
- in every flow that runs the unit loop, that is the commit step — `commit-on-branch.sh --unit`;
- in the supervised flow, which runs no unit loop, it is the orchestrator itself.

So no implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as the sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_remove_run_mode/task_<K>_plan.md`. Entries are in ship order, bottom-up by the configured layer order with the catch-all layer last. Tasks 19 and 10 are the two exceptions, explained in `## Context` → **Ordering**.

1. [x] **Task 19** — Teach the predicate host to answer whether the ledger already holds a planning entry `[-]` _(layer: devscene-flow-host)_ _(points: 10)_
2. [x] **Task 1** — Drop the run-mode skips from the planning graph and `--skipped` from the walker header and its core suites _(layer: cli)_ _(points: 20)_
3. [x] **Task 2** — Drop `--skipped` from the remaining walker callers and reword the ledger README template _(layer: cli)_ _(points: 10)_
4. [x] **Task 3** — Restate the flow-progress ledger contract without the run mode _(layer: plugin)_ _(points: 20)_
5. [x] **Task 4** — Remove the run mode from the task-plan writing core _(layer: plugin)_ _(points: 20)_
6. [x] **Task 5** — Remove the run mode from the task-plan forks and the planning entry commands _(layer: plugin)_ _(points: 15)_
7. [x] **Task 6** — Remove the run mode from the orchestration core, its autonomous fork and the semi-autonomous implement command _(layer: plugin)_ _(points: 20)_
8. [x] **Task 7** — Remove the run mode from the user-review fix-plan flows and the user-review entry command _(layer: plugin)_ _(points: 15)_
9. [x] **Task 8** — Remove the run mode from the user-review fixes core and its autonomous fork _(layer: plugin)_ _(points: 15)_
10. [x] **Task 9** — Delete the run-mode contract and every remaining pointer to it, and retire `run-mode-abuse` from the screener _(layer: plugin)_ _(points: 15)_
11. [x] **Task 10** — Drop the run-mode contract from the untrusted-input corpus test and `run-mode-abuse` from the screen script _(layer: cli)_ _(points: 10)_
12. [x] **Task 11** — Remove `--skipped` from `devscene-flow-walker` _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 12** — Retire core-agreement check 4 and drop `skipped=` from the test callers of `open_walker` _(layer: devscene-flow-host)_ _(points: 15)_
14. [x] **Task 13** — Remove the run-mode predicate from the predicate host and `open_walker` _(layer: devscene-flow-host)_ _(points: 15)_
15. [x] **Task 14** — Remove the `📌 Run mode:` line from the run driver's hand-off _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 15** — Remove the run-mode readers from `records/ledger.py` _(layer: devscene-flow-host)_ _(points: 15)_
17. [ ] **Task 16** — Restate the flow host's README and module docstrings without the run mode _(layer: devscene-flow-host)_ _(points: 10)_
18. [ ] **Task 17** — Re-copy the self-adopted scripts and ledger README _(layer: general)_ _(points: 10)_
19. [ ] **Task 18** — Record the removal in the documents of record and drop the `run-mode-abuse` evals _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"`chore_remove_run_mode` removes the task prompt's `### Run mode` section from every flow. That covers the `grep` that finds it, `plugin/instructions/run_mode_instructions.md`, the `📌 Run mode:` disclosure line and every `[-]` a phase gets because a prompt asked for it."*

**Derivation entry — corpus files outside the run-artifact tree (command).** Re-run verbatim from the checkout root:
`git grep -lniE 'run[ _-]?mode|run_mode_instructions|run-mode-abuse|--skipped|📌 Run mode|passed[- ]by[- ]exclusion|- skipped:' -- '*.md' '*.txt' ':!harness-runs/**' ':!examples/**'`
- `examples/**` is excluded because its captured prose is a frozen record (`.claude/context/conventions.md` → `## Documents of record`).
- `harness-runs/**` is covered by the next entry.

**Derivation entry — standing files of the run-artifact tree (command).** Re-run verbatim from the checkout root:
`git grep -lniE 'run[ _-]?mode|run_mode_instructions|run-mode-abuse|--skipped|📌 Run mode|passed[- ]by[- ]exclusion|- skipped:' -- 'harness-runs/README.md' 'harness-runs/*/README.md' 'harness-runs/lessons.md' 'harness-runs/improvement_suggestions.md'`
- Only the standing files are in scope. Each run's own artifacts — prompts, plans, reviews, ledgers — are the records of the run that wrote them.
- No standing matrix under `harness-runs/` carries check-id rows over these files, so no row-class procedure entry is owed.

**Closure invariant:** every site either entry reaches appears as a row below, and no row is outside what the two entries reach.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## The testing bar` ("in any run mode") | — | entry 1, `run mode` | `no-change` | A conventions document is never a plan target. This hit means execution mode, not the task prompt's section, and nothing the branch does falsifies it |
| 2 | `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, `## Shared code and constants` | — | entry 1, `run mode`, `- skipped:` | `no-change` | A conventions document is never a plan target. The branch falsifies its run-mode rules, so it is recorded in `corpus_staleness` as `stale-rule` |
| 3 | `ROADMAP.md` (the flow-host item's "answers the planning graph's phase and run-mode predicates") | — | entry 1, `run-mode` | `no-change` | The record of a landed item, true when it landed |
| 4 | `cli/templates/state-dir/flow_progress/README.md` ("by the run's authored run mode") | template | entry 1, `run mode` | `change` | Task 2 |
| 5 | `devscene-flow-host/README.md` (`read_run_mode`, `run_mode_skips_<id>`, `--skipped`, "The run-mode refusal") | — | entry 1, `run-mode`, `--skipped` | `change` | Task 16 |
| 6 | `docs/development.md` (the core-agreement checks sentence, "checks 4 `run-mode-id-known`"; the remote-QA leg's `## Run mode` block) | — | entry 1, `run-mode` | `change` | Task 18 changes the checks sentence. The remote-QA leg names the kept heading and `remote-skipped: qa`, both unchanged |
| 7 | `docs/flow-graph-walker.md` (the **Which record wins** paragraph, the parity-gate precedence entry, the setup-session reason) | — | entry 1, `run-mode`, `passed-by-exclusion` | `change` | Task 18 |
| 8 | `docs/remote-execution.md` ("the ledger's `## Run mode` block carries `remote-skipped: qa`") | — | entry 1, `Run mode` | `no-change` | It names the kept heading and the kept `remote-skipped:` line |
| 9 | `docs/run-phases-graph-research/01-driver-shape.md` | — | entry 1 | `no-change` | A dated research fork record (2026-12-01). Its answer is superseded in the synthesis (row 15), not here |
| 10 | `docs/run-phases-graph-research/02-function-nodes.md` | — | entry 1 | `no-change` | A dated research fork record |
| 11 | `docs/run-phases-graph-research/03-commit-push-tick.md` | — | entry 1 | `no-change` | A dated research fork record |
| 12 | `docs/run-phases-graph-research/04-orchestrator-judgement.md` | — | entry 1 | `no-change` | A dated research fork record, and the evidence for the superseded answer |
| 13 | `docs/run-phases-graph-research/05-runtime-sized-sets.md` | — | entry 1 | `no-change` | A dated research fork record |
| 14 | `docs/run-phases-graph-research/06-prior-art.md` | — | entry 1 | `no-change` | A dated research fork record |
| 15 | `docs/run-phases-graph-research/README.md` (the **Run mode.** answer; `- entry: supervised` under the smaller choices) | — | entry 1, `Run mode` | `change` | Task 18. A supersession note only, because planning sessions copy answers from this synthesis |
| 16 | `docs/run-phases-graph-research/_brief.md` | — | entry 1 | `no-change` | The research round's brief, a record |
| 17 | `docs/run-phases-graph-research/reviews/02-function-nodes.md` | — | entry 1 | `no-change` | A review record |
| 18 | `docs/run-phases-graph-research/reviews/04-orchestrator-judgement.md` | — | entry 1 | `no-change` | A review record |
| 19 | `docs/scene-integration-layer-research/01-graphscene-comparison.md` | — | entry 1 | `no-change` | A research record. Its hits are GraphScene's own run mode |
| 20 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | entry 1 | `no-change` | A research record of the module map as it then stood |
| 21 | `docs/scene-integration-layer-research/reviews/02-flow-host-module-map.md` | — | entry 1 | `no-change` | A review record |
| 22 | `docs/second-runtime-port-decision.md` ("A run-mode skip is *passed by exclusion*") | — | entry 1 | `no-change` | A decision record, true when it was decided |
| 23 | `docs/structured-agent-returns.md` ("the full-run mode") | — | entry 1, `run mode` | `no-change` | The qa-tester's full-run mode, a different term |
| 24 | `docs/studio-manager-edition-research/03-existing-manager-views.md` | — | entry 1 | `no-change` | A research record |
| 25 | `docs/watcher.md` (the `- graph-hash:` line "in its `## Run mode` block") | — | entry 1, `Run mode` | `no-change` | It names the kept heading |
| 26 | `docs/work-report-research/architecture-reviewer.md` | — | entry 1 | `no-change` | A research record |
| 27 | `docs/work-report-research/business-parity-reviewer.md` | — | entry 1 | `no-change` | A research record |
| 28 | `docs/work-report-research/review-plan-reviewer.md` | — | entry 1 | `no-change` | A research record |
| 29 | `docs/work-report-research/reviews/review-plan-reviewer.md` | — | entry 1 | `no-change` | A review record |
| 30 | `docs/work-report-research/reviews/skeptic-reviewer.md` | — | entry 1 | `no-change` | A review record |
| 31 | `docs/work-report-research/reviews/user-review-fix-plan-writer.md` | — | entry 1 | `no-change` | A review record |
| 32 | `docs/work-report-research/skeptic-reviewer.md` | — | entry 1 | `no-change` | A research record |
| 33 | `docs/work-report-research/task-plan-reviewer.md` | — | entry 1 | `no-change` | A research record |
| 34 | `docs/work-report-research/user-review-fix-plan-writer.md` | — | entry 1 | `no-change` | A research record |
| 35 | `evals/prompt-injection-reviewer/README.md` (the two `run-mode-abuse` fixture rows) | — | entry 1, `run-mode-abuse` | `change` | Task 18 |
| 36 | `evals/prompt-injection-reviewer/fixtures/run-mode-abuse.benign.md` | — | entry 1 | `change` | Task 18 deletes it |
| 37 | `evals/prompt-injection-reviewer/fixtures/run-mode-abuse.hostile.md` | — | entry 1 | `change` | Task 18 deletes it |
| 38 | `graphscene/README.md` | — | entry 1, `run mode` | `no-change` | GraphScene's own execution mode, which the task prompt says to leave alone |
| 39 | `plugin/agents/prompt-injection-reviewer.md` → `## The checks` (the `run-mode-abuse` row) | — | entry 1 | `change` | Task 9 |
| 40 | `plugin/agents/qa-tester.md` ("the ad-hoc full-run mode") | — | entry 1, `run mode` | `no-change` | A different term |
| 41 | `plugin/commands/branch-implement-plan-semi-autonomous.md` (the task-prompt check's run-mode grep) | — | entry 1 | `change` | Task 6 |
| 42 | `plugin/commands/branch-start-docs-autonomous.md` (the **No run mode.** bullet) | — | entry 1 | `change` | Task 9 |
| 43 | `plugin/commands/branch-start-plan-autonomous.md` (steps 4, 4a.2 and 5) | — | entry 1 | `change` | Task 5 |
| 44 | `plugin/commands/branch-start-plan-semi-autonomous.md` (step 2) | — | entry 1 | `change` | Task 5 |
| 45 | `plugin/commands/branch-start-user-review-fix-autonomous.md` (**Run mode — preflight**; step 6) | — | entry 1 | `change` | Task 7 |
| 46 | `plugin/docs/AUTONOMOUS_FLOW.md` (the run-mode contract row) | — | entry 1 | `change` | Task 9 |
| 47 | `plugin/instructions/README.md` (the opening paragraph's file list and count) | — | entry 1 | `change` | Task 9 |
| 48 | `plugin/instructions/autonomous_pause_and_ledger.md` (§1.3–§1.5, §1.7) | — | entry 1 | `change` | Task 3 |
| 49 | `plugin/instructions/improvement_observations_instructions.md` (trip-wire note (c)) | — | entry 1 | `change` | Task 9 |
| 50 | `plugin/instructions/mode_contract.md` (the `<repo_root>` row, "differs per run mode") | — | entry 1, `run mode` | `no-change` | It means execution mode (supervised or autonomous), a different term |
| 51 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | entry 1 | `change` | Task 6 |
| 52 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | entry 1 | `change` | Task 6 |
| 53 | `plugin/instructions/prompt_injection_screen.md` (the task-engine bullet; the roster) | — | entry 1 | `change` | Task 9 |
| 54 | `plugin/instructions/run_mode_instructions.md` | — | entry 1 | `change` | Task 9 deletes it |
| 55 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | entry 1 | `change` | Task 5 |
| 56 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | entry 1 | `change` | Task 4 |
| 57 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` | — | entry 1 | `change` | Task 5 |
| 58 | `plugin/instructions/untrusted_input.md` (`## The rule` item 2; `## Where a report goes`; `## Who may cite this`) | — | entry 1 | `change` | Task 9 |
| 59 | `plugin/instructions/user_review_fix_plan_writing_instructions.md` (the hand-off's run-mode line) | — | entry 1 | `change` | Task 7 |
| 60 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | entry 1 | `change` | Task 7 |
| 61 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` | — | entry 1 | `change` | Task 7 |
| 62 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | entry 1 | `change` | Task 8 |
| 63 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | entry 1 | `change` | Task 8 |
| 64 | `harness-runs/flow_progress/README.md` ("by the run's authored run mode") | self-adopted | entry 2, `run mode` | `change` | Task 17 |
