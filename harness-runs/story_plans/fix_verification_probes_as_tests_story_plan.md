# Story: Verification probes become committed tests

## Context

A plan could tell a task to prove a check by writing throwaway probe files into the source tree, running the check and deleting them before the commit. An unattended run cannot delete, so a run that does this parks, and it parks again on a remote resume. This branch removes the pattern at its source and leaves nothing for a run to clean up. The plan writer steers Verification towards a committed test that holds the violating input as data and runs in the test gate on every later run. Both plan reviewers, task-plan-reviewer and architecture-reviewer, grade a write-then-delete Verification step as a Must Fix, even when the probe is listed as a temporary target. The probe route states that a probe file never goes into the source tree. The conventions skeleton's testing-bar bullet carries the line "a probe that proves a check becomes a committed test", so `/devscene:analyze` writes that line into each adopter's conventions. A corpus test keeps those statements aligned. Every rule here is prose, test or configuration that every execution mode reads, so the fix holds for the local watcher and the remote job alike.

**Owner's decision on done-when #4 (2026-12-10, clarification answer 1, option D).** No new detection check for a leftover probe: no Pass 0 sweep row, no gate check against a probe file-name pattern and no untracked-file gate. Done-when #4 is met by the convention and its enforcement: the plan-writer rule; the Must Fix in task-plan-reviewer and architecture-reviewer for a write-then-delete Verification step, with its row in each reviewer's `### Must Fix triggers` table; and a corpus test asserting that wording in the plan writer, both plan reviewers, the conventions skeleton's testing-bar bullet and `probe_route.md`. The decisions on record in `docs/analyze.md` §13 (d), (g) and (h) stand unchanged. Grade the plan against this decision, not against the task prompt's original "catches a leftover probe" wording.

**Ship-order exception.** The two `plugin` tasks ship before the `cli` task, against the configured layer order. The `cli` task adds a test that asserts text the `plugin` tasks write, and that test would fail if it landed first. The `general` task, which registers that test as a tree guard, ships last.

**Top risks:** the likeliest failure is a new reviewer Must Fix with no matching triggers-table row, or a grading phrase slipped into the plan writer's prose, either of which breaks the existing Must Fix triggers corpus guard. Task 2 guards the first by fixing the row's exact cell, and Task 1 guards the second by keeping grading words out of the writer. The second risk is the shared literal drifting between the five files, which Task 3's corpus test catches and Task 4 keeps running on every later edit to those files.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. So no implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_verification_probes_as_tests/task_<K>_plan.md`.

1. [x] **Task 1** — Steer plan Verification to a committed test and keep probes out of the source tree _(layer: plugin)_ _(points: 10)_
2. [x] **Task 2** — Grade a write-then-delete Verification step Must Fix in both plan reviewers _(layer: plugin)_ _(points: 15)_
3. [ ] **Task 3** — Add the probe-becomes-test line to the conventions skeleton and its corpus test _(layer: cli)_ _(points: 15)_
4. [ ] **Task 4** — Register the probe-becomes-test corpus test as a tree guard _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

> - The plan writer's instructions steer a task's Verification away from files it would have to delete, and towards a committed test that exercises the check.
> - The plan reviews flag a write-then-delete verification step, instead of only asking for the temp files to be listed as targets.
> - If the conventions skeleton changes, its `## Testing bar` carries the "probe becomes a test" line.

**Derivation entry A: files that state how a task's Verification is written or graded (command).** Re-run verbatim from the repository root: `git grep -l -F '**Verification:**' -- plugin cli/templates docs`

**Derivation entry B: the probe route and every file that cites it (command).** Re-run verbatim: `git grep -l -e 'probe_route.md' -e '^# The probe route' -- plugin cli/templates docs`

**Derivation entry C: the testing bar, in the skeleton and in this repository's conventions (command).** Re-run verbatim: `git grep -l -e 'the testing bar a change clears' -e '^## The testing bar' -- cli/templates .claude/context`

**Derivation entry D: standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md harness-runs/improvement_suggestions.md`. **Artifact:** the two standing ledgers under `harness-runs/`. **Traversal:** each file's `## ` topic headings in file order, then the one-line entries under each. **Decision rule:** an entry is reached when it states how a plan's Verification step proves a check, or when it permits or forbids planting a file in the source tree to be removed before the commit. A measurement probe graded on what reached the disk is not reached.

**Closure invariant:** every site an entry above reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/task-plan-writer.md` → `## Process` step 7 (b), the `**Work:**` / `**Verification:**` bullet | — | entry A | `change` | Task 1 |
| 2 | `plugin/instructions/probe_route.md` → `## The route` | — | entry B, `^# The probe route` | `change` | Task 1 |
| 3 | `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)` and `### Must Fix triggers` | — | entry A | `change` | Task 2 |
| 4 | `plugin/agents/architecture-reviewer.md` → the check list, `### Must Fix triggers` and the scope-boundary "**Only architecture violations,**" sentence | — | entry A | `change` | Task 2 |
| 5 | `cli/templates/claude/context/conventions.md` → the "the testing bar a change clears" bullet | — | entry C | `change` | Task 3 |
| 6 | `.claude/context/conventions.md` → `## The testing bar` | — | entry C | `no-change` | This is a conventions document, which no task edits. The branch falsifies nothing it states, because it never sanctions a write-then-delete probe. It only lacks the new line, which a supervised `/devscene:analyze` re-run carries over from the skeleton. |
| 7 | `plugin/agents/layer-implementer.md` → **The probe route, in every mode.** | — | entries A and B | `no-change` | It points at `probe_route.md` → `## The route` and never restates it, so it inherits Task 1's sentence. Its mutation-script case edits and reverts an existing file, which is not a file to delete. |
| 8 | `plugin/instructions/unit_loop_core.md` → `## The test-run rule` and the probe-route roster line | — | entries A and B | `no-change` | It governs which tests a unit runs. A committed test the task creates is already its own test file under point 3. |
| 9 | `plugin/agents/branch-reviewer.md` → probe-route citations | — | entry B | `no-change` | It cites `## A reviewer's probe`, whose probe lives under `<state_dir>/scratch/` and is unchanged. |
| 10 | `plugin/agents/layer-reviewer.md` → probe-route citations | — | entry B | `no-change` | Same as row 9. |
| 11 | `plugin/agents/review-plan-reviewer.md` → probe-route citations | — | entry B | `no-change` | Same as row 9. |
| 12 | `plugin/agents/skeptic-reviewer.md` → probe-route citations | — | entry B | `no-change` | Same as row 9. |
| 13 | `docs/development.md` → the `probe` sub-command paragraph of `scripts/python-service.sh` | — | entry B | `no-change` | It describes the scratch-directory package-environment form, which is unchanged. |
| 14 | `plugin/samples/sample_story/task_1_plan.md` → `**Verification:**` | — | entry A | `no-change` | It verifies with a committed round-trip test and plants nothing. |
| 15 | `plugin/samples/sample_story/task_2_plan.md` → `**Verification:**` | — | entry A | `no-change` | It verifies with a committed component test and a screenshot comparison, and plants nothing. |
| 16 | `plugin/samples/sample_story/task_3_plan.md` → `**Verification:**` | — | entry A | `no-change` | It uses an end-to-end exercise and plants nothing. |
| 17 | `plugin/samples/sample_task_plan.md` → `**Verification:**` mentions | — | entry A | `no-change` | It explains the index-plus-item split and states no Verification rule. |
| 18 | `cli/templates/state-dir/task_plans/README.md` → "Its `**Work:**` and `**Verification:**` bullets may be written as `- [ ]` sub-steps" | — | entry A | `no-change` | It describes the checkbox semantics only. |
| 19 | `docs/work-report-research/layer-implementer.md` | — | entry A | `no-change` | It is a research record of what was measured, and editing it would falsify the record. |
| 20 | `docs/work-report-research/task-plan-reviewer.md` | — | entry A | `no-change` | Same as row 19. |
