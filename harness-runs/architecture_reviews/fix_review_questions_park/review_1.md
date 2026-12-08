# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` names the wrong case of `cli/test/run-gates-park-answer.test.mjs`.** In `## What you must NOT do`, the bullet says *"Task 6 updates `cli/test/run-gates-park-answer.test.mjs` case (b) to pin this exact line"*. The only assertion on `lineStarting(mustNot, '- Do NOT open a park')` is in case `'(f) the core forbids reading a Phase G answer and quoting one into a question file'`. Case (b) is `'(b) the consumed marker is written by the agent and tested by the core G.0'`. `task_6_plan.md` already names case (f) correctly. Task 2 says it does not edit the test, so no step fails because of this. It is a cross-task inconsistency, and the fix is to change `(b)` to `(f)` in Task 2. (Plan coherence, outside this reviewer's layering lens.)
