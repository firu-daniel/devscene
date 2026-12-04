# Code Review: fix_workflow_edit_fails_unattended_runs

## Context

**Branch:** `fix_workflow_edit_fails_unattended_runs`
**Date:** 2026-12-04
**Reviewed:** the whole branch diff against `origin/dev`, 10 files and 173 insertions. It covers:

- the workflow park point in `plugin/agents/layer-implementer.md` (Task 1), `plugin/agents/task-plan-writer.md` (Task 2) and `plugin/agents/task-plan-reviewer.md` (Task 3);
- the `<escalate>` reroute's park in `plugin/instructions/plan_orchestration_instructions_autonomous.md` (Task 4);
- the workflow-edit rule and its grading in `plugin/agents/conventions-writer.md` and `plugin/agents/conventions-reviewer.md` (Tasks 5 and 6);
- the corpus check `cli/test/workflow-park-point-corpus.test.mjs` (Task 7) and its seven `treeGuards` rows in `devscene.config.json` (Task 8);
- the two adopter-doc corrections in `docs/remote-execution.md` and `docs/github-issue-trigger.md` (Task 9).

20 run-artifact files were excluded from the reviewed diff.

**Pass 0.** `review-sweep.sh` over the added lines exited 0 with no hits, so no candidate became a finding. The new-exported-symbol caller check found nothing to check: the branch adds no exported symbol (the one new source file is a `node:test` suite).

**Behaviour checked end to end.** The park was traced through the shipped scripts in both execution modes.

- A layer-implementer `blocker` reaches `<escalate>` through `unit_loop_core.md` → `## The unit loop` step 3.
- A park-point question names `layer-implementer` as its origin, so on resume it reaches `task-plan-writer` through `task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` case (a). Task 2's `## Revision mode` sentence covers that dispatch.
- A local clone strictly behind the main checkout is healed, working tree included, by `hr_copy_sync_in_var` on the resumed run's first `commit-on-branch.sh` call. A job fast-forwards from `origin` through `hr_run_fast_forward_var`.
- Neither the copy's protected set (`hr_run_protected_rel_paths`) nor the job surfaces (`jobSurfacePaths`) include `.github/workflows/`, so a hand-pushed workflow commit is not refused on resume.
- An implementer that returns `implemented` with no file changed lands as an index-only unit commit (`staged: index-only`). No unit-loop caller passes `--require-work`.

These paths were read, not run.

**Tests.** The required accompanying check ships and is registered over every file it reads. Its anchors were verified by `grep`, not by running it: each `soleLine` marker occurs exactly once, and `## Process` / `## Revision mode` exist as exact lines in `task-plan-writer.md`. Whether the suite passes is for the Run gates phase.

**Parity:** `phases.parity` is `false`, so nothing was compared.

**Per-unit carry-over:** the per-unit findings root holds no review folders, so Pass 2 carried nothing over. No planning round recorded an incidental finding.

**Result:** two wording-level findings, both in `conventions-reviewer.md`. Neither is a Must Fix.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Update the conventions reviewer's corpus-pass id range from `(1)–(16)` to `(1)–(17)` _(layer: plugin)_
2. [ ] **Finding 2** — Call check (13)'s commit-message carve-out "the first" now that a second follows it _(layer: plugin)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The conventions reviewer's corpus pass still calls the document-pass id space `(1)–(16)` after check (17) was added
→ [finding_1.md](fix_workflow_edit_fails_unattended_runs_code_review/finding_1.md)

---

## Nice to Have

### 2. "The one carve-out" in the conventions reviewer's check (13) is now followed by a second one
→ [finding_2.md](fix_workflow_edit_fails_unattended_runs_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
