# Code Review: chore_planning_instructions_minimal_prose

## Context

**Branch:** `chore_planning_instructions_minimal_prose`
**Date:** 2026-12-18
**Reviewed:** the whole branch diff against `origin/dev`: the nine planning instruction files the task prompt names, the shared-block copies in the other instruction, command and flow documents, the two loosened test pins, and the facts moved into `docs/flow-graph-walker.md`. 33 run-artifact files excluded from the reviewed diff.

**Conclusions.** No behaviour an orchestrator acts on was found missing from the cut text. A probe over every changed plugin file found no changed heading, no token whose `## Resolved values` row was removed while the body still uses it, and no heading citation this branch left dangling. What is left is three pieces of text the minimal-prose bar refuses and five places where a copy or a citation was left behind by a cut.

**Tests run by this review, all passing:** `devscene-flow-host/tests/test_core_agreement.py` (109) and `tests/test_run_gates_drive.py` (28); in `cli/test/`, `run-gates-park-answer` (8), `flow-walker-ui-and-reentry` (14) and the six corpus suites that read `plugin/**/*.md` (105). The type check and the whole suite were not run; the Run gates phase runs them.

**Pass 0 sweep:** `review-sweep.sh` exited 0 with no hits, so no finding came from it. The diff adds no exported symbol.

**Per-unit findings:** the per-unit findings folder does not exist, so there was nothing to reconcile.

**Layers with no finding:**

- `devscene-flow-host`: clean on the test header and docstring rule, literals written from the rules rather than from output, support-module naming, and the import boundary of `tests/`.
- `general` (`docs/flow-graph-walker.md`): clean on documents of record. The new entries name the module or graph that holds each fact, and the facts the edited test comments cite are present in the sections they name.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Drop the two unused token rows in `plan_review_rounds.md` _(layer: plugin)_
2. [ ] **Finding 1** — Delete the clean-tree bullet from the fork-to-fork citation list _(layer: plugin)_
3. [ ] **Finding 5** — Correct where `Override 2(a)` is named in `mode_contract.md` _(layer: plugin)_
4. [ ] **Finding 3** — Delete the QA-skip reporting sentence both cores repeat from D.2 _(layer: plugin)_
5. [ ] **Finding 6** — Cut the push-guard description from three `<protected_branches>` rows _(layer: plugin)_
6. [ ] **Finding 7** — Cut the guard-hook sentence from three `<scripts_dir>` rows _(layer: plugin)_
7. [ ] **Finding 4** — Point the run-driver rows of `AUTONOMOUS_FLOW.md` at the document that describes the driver _(layer: plugin)_
8. [ ] **Finding 8** — Update the test comment that quotes a deleted sentence _(layer: cli)_

---

## Must Fix

### 1. The closed list of fork-to-fork citations now holds an entry no fork cites
→ [finding_1.md](chore_planning_instructions_minimal_prose_code_review/finding_1.md)

### 2. `plan_review_rounds.md` still declares two tokens its body never uses
→ [finding_2.md](chore_planning_instructions_minimal_prose_code_review/finding_2.md)

### 3. Both cores gain a QA-skip reporting sentence that `### D.2 Done summary` already states
→ [finding_3.md](chore_planning_instructions_minimal_prose_code_review/finding_3.md)

---

## Should Fix

### 4. `AUTONOMOUS_FLOW.md` cites core sections for run-driver behaviour they no longer describe
→ [finding_4.md](chore_planning_instructions_minimal_prose_code_review/finding_4.md)

### 5. `mode_contract.md` places the `Override 2(a)` label in a paragraph that no longer carries it
→ [finding_5.md](chore_planning_instructions_minimal_prose_code_review/finding_5.md)

### 6. Three commands keep the push-guard description in the `<protected_branches>` row
→ [finding_6.md](chore_planning_instructions_minimal_prose_code_review/finding_6.md)

### 7. Three `<scripts_dir>` rows keep a sentence about guard hooks the reader never invokes
→ [finding_7.md](chore_planning_instructions_minimal_prose_code_review/finding_7.md)

### 8. A walker test comment quotes a sentence this branch deleted
→ [finding_8.md](chore_planning_instructions_minimal_prose_code_review/finding_8.md)
