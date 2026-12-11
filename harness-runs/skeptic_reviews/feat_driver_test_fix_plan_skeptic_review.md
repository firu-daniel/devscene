# Skeptic Review: feat_driver_test_fix_plan

## Context

**Branch:** `feat_driver_test_fix_plan`
**Date:** 2026-12-11

**What was reviewed.** The whole-branch diff against `origin/dev`: 36 files, 2997 insertions and 238 deletions. 32 run-artifact files excluded from the reviewed diff. It was read in four segments:
- **plugin:** the core's G.2 split and the `fixable: 0` routes.
- **cli:** `task_run_gates.graph.json`.
- **devscene-flow-host:** `gate_rounds.py`, `gates_dispatch.py`, `gates_parks.py` with its templates, `run_gates.py`, `run_gates_run.py`, `engine_run.py`, and the `records` readers.
- **general:** the docs.

**De-duplicated against** the committed code review, `harness-runs/code_reviews/feat_driver_test_fix_plan_code_review.md`, and its three findings. Also against the architecture review, `harness-runs/architecture_branch_reviews/feat_driver_test_fix_plan_arch_review.md`, and its two findings. No parity review exists: `phases.parity` is `false`. The planning rounds' three incidental leads were all already taken up by the code review.

**Adversarial checks.**
- **Check 1, wiring.** `on_plan_committed` → `ReviewAnswers.review_committed`, `answers.deliver` → `GatesPromptBuilder`, `pairs_naming_index`, `MAX_GATE_ROUNDS` and `gate_log_path` each have a live caller.
- **Check 2.** Runtime-address leg: the lane log path, the plan path and the review-folder path compose as the core's `## Setup` states. The parity leg is inert.
- **Check 3, citations.** The cited lessons, *"A park is left only by its answer"*, *"An answered park is archived only once the unit it rules on has landed"* and *Code structure*, exist. So does the core's **Which Phase G answers G.0 consumes.** paragraph.
- **Route traces.** Each of these was traced through `resolve_gate_round` and the graph and matches G.0–G.3:
  - a fresh fail;
  - a `fixable: 0` plan, with and without the clause;
  - the answer-mode revision on a modified tracked index;
  - the j − 1 recovery after a landed commit;
  - the round-cap seam;
  - held and consumed pairs.

**Headline.** One net-new Must Fix. The driver's `error` park for the writer and the architecture gate drops the failure reason that the drive recorded. Its fixed text claims "failed its check three times" even on a single agent failure. G.2 requires the park to name the check that failed, and every other driver error park in the package quotes the recorded reason.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker:** the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. `[ ]` markers anywhere else, such as sub-step bullets inside per-finding files, are informational only, and the commit step never touches them.

Each entry resolves to a self-contained `harness-runs/skeptic_reviews/feat_driver_test_fix_plan_skeptic_review/finding_<K>.md` file through its `**Finding K**` reference.

1. [ ] **Finding 1** — Quote the dispatch's recorded failure reason in the driver's Phase G `error` park _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The driver's Phase G `error` park names no failed check, and says "three times" when the cause was one agent failure
→ [finding_1.md](feat_driver_test_fix_plan_skeptic_review/finding_1.md)

---

## Should Fix

_None._

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None. `phases.parity` is `false`, and no divergence on this branch is marked intentional.
