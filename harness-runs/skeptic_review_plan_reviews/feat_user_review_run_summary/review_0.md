# Review plan meta-review — iteration 0

## Should Fix
1. **No `plugin` clean-pass rationale, and only a one-clause `cli` one** — Structure. `harness-runs/skeptic_reviews/feat_user_review_run_summary_skeptic_review.md` → `## Context`.
   The diff touches `plugin/` (six files) and `cli/`, and neither finding lands in either layer. The Context says only that the shell heading function has a caller; it names no check drawn from `.claude/context/plugin.md`. Graded Should Fix because no failure sentence can be completed: the `plugin/` diff was read whole for this meta-review and showed no defect the review missed. The `cli/` diff was not read for it.
   **Fix:** in the index's `## Context`, add one sentence per layer naming what was checked, for `plugin` the wires and citations of Override M and `/devscene:branch-status`.

2. **The fallback arm keeps the boundary Finding 1 calls wrong, and the index does not say so** — refers to review finding #1. `finding_1.md`, last line, and the index.
   Overrides D, I and J in `plugin/instructions/user_review_fixes_instructions_autonomous.md` still read the log "newest first, down to the first `chore: Add flow-progress ledger for <branch>`". After the fix, a relaunched round whose `write-round` fails still gets the short figures from that arm. `finding_1.md` leaves it out on the ground that the rules predate this branch. The branch diff confirms that: it adds only the "On Override M's fallback arm" condition to them.
   **Fix:** name this known remainder in the index's call-out section, so the user can decide on it. Finding 1's fix stays as written.

## Nice to Have
1. **The index has no call-out section** — Structure. The index ends after `## Must Fix`; the format closes with `## Out of scope / verified-OK (intentional divergences / call-outs)`. With `phases.parity` `false` there is no parity divergence to list, so nothing is lost.
   **Fix:** add the section to the index, holding the item from Should Fix 2.

2. **Finding 2's step 4 does not say that the test helper lacks an `R5` line** — refers to review finding #2. `finding_2.md`.
   `_ledger` in `devscene-flow-host/tests/test_fix_item_entry.py` ends at `R5c`, so the new case needs an `R5` line the helper does not write.
   **Fix:** in step 4, say to add an `R5` entry with its own mark parameter, default open, to `_ledger`.

## Confirmed by reading, not run

Both findings' mechanisms and fixes were checked against `review_round_scope.py`, `fix_item_entry.py`, `engine_run.py`, `setup_functions.py`, `user_review_setup.graph.json`, the `commit-on-branch.sh` header and the existing tests. The review's two probes were not run again.
