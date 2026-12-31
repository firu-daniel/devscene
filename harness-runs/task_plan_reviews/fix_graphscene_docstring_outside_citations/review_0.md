# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix
- **`task_1_plan.md` — a dangling reference to the removed suite stays in `test_execution_rules.py`.** The **Test docstrings.** bullet drops the `cli/test/planning-driver-control.test.mjs` citation from the module docstring but leaves its "Deliberately not covered" item "The escalation-resume cases (a)-(d): which gates a resume re-dispatches is the host's." The labels (a)-(d) are cases of that same removed suite, defined nowhere in the package, so the item does not make sense once the package stands alone. Neither the new scanner nor the Verification `grep` catches it.
  **Fix:** have the bullet also reword that item without the case labels, for example "Which gates a resume re-dispatches: the host's."
- **Story index — `## Context` carries some of Task 1's own detail.** "with or without the leading `graphscene/`" is the scanner's resolution rule, and "one planted case per clause, a clean case and a run over the real tree" lists Task 1's test cases. Both are already stated in `task_1_plan.md` and agree with it, so no implementer builds the wrong thing.
  **Fix:** trim both from the Context.

## Nice to Have
- **`task_1_plan.md` — the new test's "Deliberately not covered:" list omits one gap the scanner bullet creates:** a bare outside file name without a document extension, such as a script's name. Add it to the list.
- **`task_1_plan.md` — no planted case covers a token that resolves only under `root/tests`,** although the scanner bullet names that as one of its three bases. Add one to the clean package.
