# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **`task_9_plan.md`, "The table and the opening": say whether the clause on `init` leaves the `<project_name>` row.** The bullet reads "End `<project_name>` after the key and what it is". It does not say whether ``(`init` defaults it to the repository directory name)`` stays. `plugin/commands/branch-prompt.md` has the same clause in its own `<project_name>` row, worded ``(`init` defaults it to the repository's directory name)``, and D2 has no phrase that reaches it. If the clause is cut, add `-e 'defaults it to the repository'` to D2, extend the reason of row 26, and add that file to Task 9's `### Targets`. If it stays, name the agent that needs it. This is not a Must Fix: the plan does not clearly order the cut, the two rows are worded differently, and Task 9's own bar paragraph tells the implementer to give another plugin copy the same edit.
