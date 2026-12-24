# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix
1. **`task_5_plan.md` — the second cause states a contested ratio as shown.** The Work bullet has the document say "The conditions of a round cost about as much again as the tests themselves. The comparison with the maintainer's runs shows this." The task's own figures on 4 workers are 492 s and 634 s outside a round against 1,031 s inside one, which is 1.6 to 2.1 times, so "about as much again" holds only for the faster run. The rounds' seconds were also taken inside a run, and no control run removed one condition alone. `harness-runs/lessons.md` → `## Evidence and measurement` keeps in-run wall-clock figures out of documents of record and attributes an effect only after such a control. The task prompt asks for these causes and their evidence, so keep the figures.
   **Fix:** have the bullet give the range (a round took 1.6 to 2.1 times as long as the maintainer's two runs on 4 workers), and call the round's conditions the likely explanation, not one the comparison proves. Correct "about half as long" in the evidence table the same way. This is outside the layering lens and does not block. It rests on arithmetic over the figures the plan quotes; no timing was re-run.
