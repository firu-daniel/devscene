# Review plan meta-review — iteration 0

## Should Fix

1. **The index gives no clean-pass rationale for three touched layers** — refers to "Structure", the index `harness-runs/skeptic_reviews/feat_user_review_setup_driver_skeptic_review.md`.
   The diff touches `cli`, `plugin` and `general` as well as `devscene-flow-host`, where the only finding sits. The Context says that the new functions, constants and graph nodes are reached from the watcher's launch, and names no check for the plugin text, the watcher's classification or the documentation. This is not a Must Fix: reading the watcher, run library and plugin command and instruction diffs showed no missed defect. That was by reading only, and the `general` documents were read only where they describe a round's start.
   **Fix:** in the index's Context, add one line per layer naming what was checked there.

2. **The fix leaves one description of the resume rule incomplete** — refers to review finding #1, `finding_1.md`.
   The finding updates `devscene-flow-host/README.md` and the `setup_run.py` docstring. `docs/flow-graph-walker.md` → `### The start of a user-review round` also records when a saved setup walk is dropped: "**A saved setup walk is dropped when a new round starts**, unless it is parked and a question is still open". After the fix, a walk saved after the screen is dropped within a round too.
   **Fix:** in `finding_1.md`, add a sub-step that records the new rule and its reason beside that bullet, and add `general` to the layer tag of the index's readiness entry.

## Nice to Have

1. **One test docstring is not named** — refers to review finding #1, `finding_1.md`.
   The module docstring of `devscene-flow-host/tests/test_setup_run.py` lists the saved-walk rules of the `user_review` engine, and the finding changes one of them without naming that docstring.
   **Fix:** in the sub-step for that file, add that its docstring states the new rule.
