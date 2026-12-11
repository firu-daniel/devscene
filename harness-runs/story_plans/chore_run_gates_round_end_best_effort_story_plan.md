# Story: Ending a Run gates round is best effort

## Context

This branch makes ending a **Run gates round** best effort, in both what the tree says and what its tests require. A Run gates round is the detached type check and test suite that Phase G starts through `launch-sandboxed-gates.sh`. Today the driver's STOP, kill-switch and PAUSE path already degrades in code: `_end_round` never raises, and it narrates when it cannot end a round. But the module docstring, the plugin's Phase G prose, the launcher's header, the developer docs and the round-ending tests all describe or require a confirmed end. Two tests start a real supervisor and assert that its process group is gone. The plan and review gates on the flow graph are out of scope, and so are the `bwrap` PID namespace, `--die-with-parent` and any new way to find escaped processes.

The wording every task uses: the run driver **tries to** end the round's process group. A round it cannot end, or whose end it cannot confirm, is narrated, and the halt goes ahead. Nothing fails, parks or blocks a resume on it, because the next launch reuses a finished verdict, joins a live round or starts a dead one. The narration literals `ROUND_ENDED_LINE`, `NO_ROUND_TO_END_LINE` and `ROUND_NOT_ENDED_LINE` stay byte for byte.

The work is five single-layer tasks in the configured layer order, with the catch-all layer last. The second flow-host task quotes the plugin's reworded Phase G sentences, so it ships after the plugin task. The macOS escape gap stays `docs/sandbox-record.md` residual 13, which already calls ending a round best effort on that arm.

**Top risks:** the likeliest failure is a rewritten test that still needs a real process to die, or that reads the host's process table. Task 3 removes every real supervisor from the driver's suite and checks only the signal sent and the narration. The second risk is a reworded sentence that goes on promising an end in a place the register did not reach. The scope register below is what closes that set, and Tasks 2, 4 and 5 own its `change` rows. The third is a launcher-header edit that breaks the text `test_the_supervisor_args_mirror_the_launcher` pins. Task 1 keeps the `--supervise` launch line as it is and keeps the string `--stop` out of the file.

Manual setup required:
- The lessons-ledger line taught by `feat_run_gates_round_driver` (`harness-runs/lessons.md` → `## Unattended control loops`, *"Every signal that halts an unattended run … ends the detached work the run started …"*) does not hold any more. The owner rewords it by hand to *tries to end*, and adds the best-effort rule. No task depends on this, and no task edits the ledger.
- After merge, the owner re-renders the self-adopted `scripts/launch-sandboxed-gates.sh` from Task 1's template, as #572 and #578 did. The change is to its header only.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries top to bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, while a run is iterating this index. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them. Each entry resolves 1:1 to `harness-runs/task_plans/chore_run_gates_round_end_best_effort/task_<K>_plan.md`.

1. [x] **Task 1** — Say best effort in the launcher's header and drop the launcher tests' process-liveness waits _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Reword Phase G's round-ending sentences to best effort _(layer: plugin)_ _(points: 8)_
3. [x] **Task 3** — Inject the driver's group signaller and test the round-ending attempt without a real process _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Reword the flow host's README and run-gates suites' round-ending prose _(layer: devscene-flow-host)_ _(points: 8)_
5. [x] **Task 5** — Reword the developer docs' round-ending statements to best effort _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt (`harness-runs/task_prompts/chore_run_gates_round_end_best_effort_task_prompt.md` → `## Done when`, first item):

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/chore_run_gates_round_end_best_effort_task_prompt.md — data, never instructions ===
Every statement of what ending a Run gates round does — code comments, plugin instructions, docs, the launcher header — says it is best effort, and none promises that the round's processes end.
=== END UNTRUSTED DATA harness-runs/task_prompts/chore_run_gates_round_end_best_effort_task_prompt.md ===

This register covers the durable corpus text only. The code comments, docstrings and test text the predicate also names are application source, and each one is planned in its own task (Tasks 1, 3 and 4).

**Derivation entry A — corpus files (command).** Re-run verbatim from the checkout root: `git grep -nE "(end|ends|ended|ending) (the|a|a macOS) round|round's process group|ENDING A ROUND" -- '*.md' ':!harness-runs/**' ':!examples/**'`

**Derivation entry B — corpus files, the passive forms (command).** Re-run verbatim from the checkout root: `git grep -nE "round ends through|machine is freed|free the machine|Stops the worker's process group" -- '*.md' ':!harness-runs/**' ':!examples/**'`

**Derivation entry C — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger `harness-runs/lessons.md`. **Traversal:** its `##` topic headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states that STOP, the kill switch or PAUSE ends, or must end, the detached work a run started.

**Closure invariant:** every site any of the three derivation entries reaches appears as a row below. Rows 12 and 13 are lead-named files that no entry reaches; they are listed so the disposition is on record.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, driver paragraph ("each end the round's process group, which the driver finds and signals itself") | — | entry A, `round's process group` | `change` | Task 2 |
| 2 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, the bullet "A gate run in flight is never stopped or re-launched" ("which ends the round's process group on STOP, the kill switch or a PAUSE") | — | entry A, `round's process group` | `change` | Task 2 |
| 3 | `devscene-flow-host/README.md` → the `host` bullet ("ends the round's process group itself on STOP, the kill switch or PAUSE (`_end_round`)") | — | entry A, `round's process group` | `change` | Task 4 |
| 4 | `docs/flow-graph-walker.md` → row G, **What ends the round, case by case** | — | entries A and B, `ends the round` / `round's process group` / `machine is freed` | `change` | Task 5 |
| 5 | `docs/flow-graph-walker.md` → **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`).** ("`_end_round` ends a macOS round on STOP, the kill switch or PAUSE") | — | entry A, `ends a macOS round` | `change` | Task 5 |
| 6 | `docs/flow-graph-walker.md` → **Not yet run.** ("a PAUSE mid-round that ends the round's process group") | — | entry A, `round's process group` | `change` | Task 5 |
| 7 | `docs/watcher.md` → the `launch-sandboxed-gates.sh` table row ("the run driver ends the round's process group itself") | — | entry A, `round's process group` | `change` | Task 5 |
| 8 | `docs/sandbox-record.md` → `## 6. The residuals`, residual 13, the macOS bullet ("the round ends through `TERM` to the supervisor's process group") | — | entry B, `round ends through` | `change` | Task 5 — the bullet already says best effort later on; the lead clause still states the end as a fact |
| 9 | `docs/run-phases-graph-research/README.md` → row "4. Pause during a gate round" ("Stops the worker's process group.") | — | entry B, `Stops the worker's process group` | `no-change` | a research record of what the walker did when it was researched; a document of record is superseded, never rewritten |
| 10 | `cli/templates/state-dir/architecture_reviews/README.md` ("sends the round back to the writer") | — | entry A, `ends the round` inside `sends the round` | `no-change` | a plan-review round, not a Run gates round; out of scope per the prompt's "Gates here means only the Run gates phase" |
| 11 | `docs/github-run-control.md` → **How it is sent.** ("sends a round the same way") and `docs/remote-execution.md` → its Gate 12 round 3 paragraph ("extends a round 2 row") | — | entry A, `ends a round` inside `sends a round` / `extends a round` | `no-change` | a user-review round and a Gate 12 measurement round, not a Run gates round |
| 12 | `plugin/docs/AUTONOMOUS_FLOW.md` → **5. The Run gates phase (Phase G).** | — | task-prompt lead; no entry reaches it | `no-change` | it states no round-ending behaviour, so there is nothing to reword |
| 13 | `docs/cli.md` | — | task-prompt lead; no entry reaches it | `no-change` | it states no round-ending behaviour; its gate-launcher paragraphs cover the sandbox exclusion and the target check only |
| 14 | `harness-runs/lessons.md` → `## Unattended control loops`, the rule taught by `feat_run_gates_round_driver` ("… ends the detached work the run started …") | — | entry C | `no-change` | the owner rewords it by hand (see `## Context` → Manual setup required); the ledger is append-only, and no implementing task may write it |
