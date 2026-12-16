# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_6_plan.md`: Task 4's revision makes the "the heading occurs exactly once" ambiguity certain in `conventions-reviewer.md`. This is round 1 Should Fix 5, which the revision now reaches.** Task 4 now requires the `18.` line itself to carry `` `## Minimal prose — every line carries a rule` ``. Counted as a substring, the heading text therefore occurs twice in `plugin/agents/conventions-reviewer.md`, as it already did in `layer-implementer.md`. Task 4's own verification counts whole lines (`grep -c '^## Minimal prose — every line carries a rule$'`), but Task 6's **Work** bullet says only "the heading occurs exactly once in each of …". The Task 6 implementer owns the test and would see the failure on its verification run, so no Must Fix failure sentence completes. State in Task 6 that the count is of whole lines equal to `## Minimal prose — every line carries a rule`. That matches Task 4's grep.

## Nice to Have
1. **`task_4_plan.md`:** the new `18.`-line verification grep (`'^18\. \*\*Every line carries a rule\.\*\*.*## Minimal prose — every line carries a rule'`) does not check the backticks that the **Work** bullet and Task 6's **Depends on** both put around the citation. Including them in the pattern would make the verification match exactly what Task 6 depends on.
