# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_18_plan.md` — the target list is still open.** "any other suite there that expects a hand-over at `E` with nothing tested" leaves the targets to the implementer. Name the suites.
2. **Story index, `## Scope register` row 28 — the reason for `docs/development.md` still does not hold.** Its Gate 3 paragraph lists by path the graphs that `npm run validate:graphscene-schema` validates, and Task 30 adds one. Make the row `change` and give the sentence to Task 30 or 32.

## Nice to Have
1. **`task_10_plan.md` — the reach of the "not verified" rule.** "in the same sentence" does not say what ends a sentence. With a semicolon or a line break not counted as an end, "the server did not start; the check …" reads as an unverified server. Name the marks that end a sentence in the docstring's rule.
