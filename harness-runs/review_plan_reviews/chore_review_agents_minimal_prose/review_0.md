# Review plan meta-review — iteration 0

## Should Fix
1. **The Context names absolute machine paths** — refers to "Structure". File: `harness-runs/code_reviews/chore_review_agents_minimal_prose_code_review.md` (`## Context`, **Pass 0 sweep.** bullet): "`bash <repo_root>/scripts/review-sweep.sh --repo ~/Work/devscene-chore_review_agents_minimal_prose`".
   This index is a committed artifact. `.claude/context/conventions.md` → `## The testing bar` says *"The self-containment gate binds every commit: nothing in this tree may name a location on the machine that wrote it"*. Both paths in this bullet name the home directory of the machine that wrote it, so gate 6a (`scripts/check-machine-paths.sh`) reports the line once the index is committed. This is not a Must Fix: gate 6a only reports and never fails a round, and the bullet is a record of a sweep, not a step the fix loop follows. The readiness list, the pointers and the three finding files are unaffected.
   **Fix:** in the index only, write the command repo-relative and drop the machine root: `` `bash scripts/review-sweep.sh --repo <repo_root>` `` (or `--repo .`). Change nothing else in the bullet and touch no finding file.
