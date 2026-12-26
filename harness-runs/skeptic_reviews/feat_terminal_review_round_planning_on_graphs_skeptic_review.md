# Skeptic Review: feat_terminal_review_round_planning_on_graphs

## Context

**Branch:** `feat_terminal_review_round_planning_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the diff `origin/dev...HEAD`, 86 files. 50 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (1 finding); the parity phase is off, so there is no parity review. The flow host's source diff was read in full, with the shipped scripts and the round's plugin files. The new suites were read by their case names and in part, and the longer documents only where a check led there. The test suites were not run; one probe was run, for Finding 1.

**Conclusion:** one net-new finding, a Must Fix in the flow host: a typed round no longer asks about the user's uncommitted edit of the improvement observations, and commits it. The operator documentation changes with it. What was checked and held: every new function and the `observations` verb have a caller on the path that needs them; a writer's restore cannot erase a return that is still owed, nor an edit of the user's that the run can tell from its own; an older round's walk or record does not carry over into a new round; the observations are handed over once across changes of route; and no citation of a removed plugin heading was found. No plan file holds an `**Assumption:**` line, and no planning review holds an incidental finding.

**`cli` layer:** clean. `flow-walker.sh` hands `observations` the main checkout and no `--flows`, which are exactly the flags the flow host's `arguments.py` takes for that verb, and the `outerLoopScripts.ts` change is a comment that leaves the script's `agentInvocable` value as it was.
**`devscene-run-report` layer:** clean. `render/review_round.py` now imports `REVIEW_ROUND_HEADING` from `devscene_flow_host.records`, the only part of the flow host this package may import, and the heading's text is unchanged.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Ask about the user's edit of the improvement observations before a typed round goes on _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A typed round commits the user's uncommitted edit of the improvement observations without asking
→ [finding_1.md](feat_terminal_review_round_planning_on_graphs_skeptic_review/finding_1.md)
