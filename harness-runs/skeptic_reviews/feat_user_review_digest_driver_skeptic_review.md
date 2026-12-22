# Skeptic Review: feat_user_review_digest_driver

## Context

**Branch:** `feat_user_review_digest_driver`
**Date:** 2026-12-22
**Reviewed:** the whole branch diff against `origin/dev`, adversarially: the `user_review_clarification_digest` graph, the round's digest row on the run driver, the shared digest functions' `entry` and `leave_clean`, the tick reopening, the unfinished paths, the engine session's Override J and ledger prose, the documentation, and the suites for the new row. 39 run-artifact files excluded from the reviewed diff.

De-duplicated against the committed code review (1 finding) and architecture review (3 findings). `phases.parity` is `false`, so there is no parity review and the parity check did not run. No per-task file records an assumption. The one planning-round lead about the shipped documents, `docs/watcher.md` step 1, was already raised by the code review.

**Conclusion: no net-new finding.** What was checked:

- **Wiring.** The new flow has its phase-table row, its runner, its resolved check, its shipped-table row, its schema-validation entry and its agreement-check rows. `unfinished_digest_paths` and the `R5c` reopening are both called before the graph-change gate and the setup row, which is where a stale tick or a modified digest would otherwise be committed or park the round.
- **Interrupted drives.** Traced by hand: a stop between `write` and `commit`, a kill inside the commit with the walk kept or lost, a stop at `tick`, a fresh checkout without the uncommitted digest, and a drive lost after the commit. None ticks `R5c` in a commit while a digest that could still be written is lost, and none repeats a block.
- **Failures.** A failed write or a refused commit leaves a tracked digest at its bytes in `HEAD` and unstaged, and an untracked one on disk unstaged, so the next launch's working tree check does not park on it.
- **Task run.** With the defaults of `entry` and `leave_clean`, the shared functions take the same path as before the branch.
- **Citations.** The decisions the code and documents attribute to the task prompt (2026-12-14 on the script writing the blocks, 2026-12-22 on the working tree check, best-effort, no migration) are in the prompt and say what is claimed.
- **Done summary.** The count takes only bare `## question_<n>` headings, at `HEAD` less the round's ledger commit, so earlier blocks and an engine session's blocks are not counted.

`npm run validate:graphscene-schema` was run and reports every graph valid, the new one included. The flow host's test suites were read, not run; the behaviour above is confirmed by reading the code and those suites.

The architecture review's finding 3 is ticked, but its edit was refused by the tool layer: `.claude/context/devscene-flow-host.md` still leaves the digest row out of its `row_ran` list. It is already raised there, so it is not filed again here.

---

## Phase 2 Readiness — Ordered Fix List

No findings.
