# Code Review: fix_verification_probes_as_tests

## Context

**Branch:** `fix_verification_probes_as_tests`
**Date:** 2026-12-10
**Reviewed:** the whole branch diff against `origin/dev`, 7 files:
- the plan writer's `**Work:**` / `**Verification:**` rule (`plugin/agents/task-plan-writer.md`);
- the write-then-delete Must Fix check and its `### Must Fix triggers` row in `plugin/agents/task-plan-reviewer.md` and `plugin/agents/architecture-reviewer.md`, plus the architecture reviewer's scope-boundary sentence;
- the new `## The route` sentence and the three new roster entries in `plugin/instructions/probe_route.md`;
- the testing-bar bullet of the conventions skeleton (`cli/templates/claude/context/conventions.md`);
- the new corpus test `cli/test/probe-becomes-test-corpus.test.mjs`;
- its five `treeGuards` entries in `devscene.config.json`.

Two-pass mode was requested, but `harness-runs/task_plan_point_reviews/fix_verification_probes_as_tests_task_plan/` does not exist, so Pass 2 had nothing to reconcile. 15 run-artifact files were excluded from the reviewed diff.

**Headline.** The branch meets the task prompt's done-when items as the owner's recorded decision (story `## Context`, option D) narrows them:
- the writer steers Verification to a committed test;
- both plan reviewers grade a write-then-delete Verification step Must Fix, each with a matching triggers row;
- the skeleton's testing-bar bullet carries the literal;
- a corpus test, registered as a tree guard over all five files, holds the shared literal in place. This satisfies the `## Agent prose` lesson on shipping a static check when a rule is stated in two places.

**Tests.** The new suite opens with the rule it enforces and includes drift cases. It was run through a reviewer's probe (`bash scripts/scratch-run.sh harness-runs/scratch/branch_review_corpus_probe.mjs`, which imports the suites). Together with `cli/test/must-fix-triggers-corpus.test.mjs` it gave `# tests 21`, `# pass 21`, `# fail 0`. A second probe run of the six other plugin-covering guards gave `# tests 40`, `# pass 40`, `# fail 0`: `main-repo-resolution-corpus`, `untrusted-input-corpus`, `commit-step-calls`, `diff-base-corpus`, `no-container-home-paths` and `workflow-park-point-corpus`. `agent-return-schemas` was not probed. The full suite belongs to Run gates.

**Sweep and other checks.**
- Pass 0's grep sweep (`review-sweep.sh`) exited `0` with 0 hits, so 0 findings came from it.
- Half (b) found no new exported symbols.
- No `**Assumption:**` lines and no planning-round incidental findings were found.
- Parity is off (`phases.parity` is `false`).

**Findings.** Three remain, none Must Fix: a bare-filename plugin citation, one restated clause, and one header comment's wording.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom, and the committing role flips each one to `[x]` when its fix lands. That role is the commit step (`commit-on-branch.sh --unit`) in every flow that runs the unit loop, and the orchestrator itself in the supervised fix flow, which runs none. `[ ]` markers anywhere else, such as sub-step bullets inside per-finding files, are informational only, and the commit step never touches them. Each entry resolves to `harness-runs/code_reviews/fix_verification_probes_as_tests_code_review/finding_<K>.md`.

1. [x] **Finding 1** — Root the architecture reviewer's scope-boundary citation of the probe route at `${CLAUDE_PLUGIN_ROOT}` _(layer: plugin)_
2. [x] **Finding 3** — Drop the branch-specific "Task 4" from the corpus test's header _(layer: cli)_
3. [ ] **Finding 2** — Trim the probe route's new sentence to the shared literal, removing the restated writer rule _(layer: plugin)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The architecture reviewer's scope-boundary sentence cites the probe route by bare filename
→ [finding_1.md](fix_verification_probes_as_tests_code_review/finding_1.md)

### 2. The probe route's new sentence repeats the plan writer's rule instead of only carrying the shared literal
→ [finding_2.md](fix_verification_probes_as_tests_code_review/finding_2.md)

---

## Nice to Have

### 3. The new corpus test's header names this branch's "Task 4", which means nothing once the branch has merged
→ [finding_3.md](fix_verification_probes_as_tests_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section is empty.
