## Goal

Make the run driver implement, review and commit the fixes of an unattended user-review round.

Today the driver stops once the fix plan is committed, and an engine session does everything from the fixes on.

## Decided

- The driver takes the round up to its last committed fix. An engine session then continues from the round's next open step.
- 2026-12-01: a resume never resets a review loop's limit. The reviews already made count.
- 2026-12-07: the implementer assumes a low-stakes gap and records the assumption. The driver parks on every blocker the implementer returns.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The UI-test plan update, Run gates and the closing steps of a round on the driver.
- The docs catalog run.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job:

- The driver implements every open fix of the round's plan, in plan order. The engine session starts at the next open step and repeats no fix.
- Every layer a fix changes is reviewed before the fix is committed. A failed review sends the fix back to the implementer with that review's file.
- The reviewer judges the assumptions the implementer recorded for the fix.
- Each fix lands in one commit with its tick and its review files. The commit type follows the fix's severity as it does today, for a Should Fix too.
- Five failed reviews of one layer park the round, with a question naming the fix, the layer and the latest review file. Reviews made before a stop count. An answer starts the limit again.
- An implementer or a reviewer that cannot do its work parks the round, with its reason.
- An answer about a fix reaches that fix's implementer. It never reaches another fix, or a fix of another round. An answer that belongs to another phase is still there for the engine session.
- A fix the implementer may not make, or whose change is already on the branch, closes as it does today.
- A stop, a pause, an API overload, a park or a lost session loses no committed fix and leads to no commit of a half-made one. The next launch continues at the first open fix, and does not park on the edits the unfinished fix left behind.
- With no unfinished fix, a modified tracked file still parks the round at its start.
- In a GitHub job, the driver stops cleanly before a fix that does not fit the job's remaining time, and the next job continues from there.
- A plan with no fixes goes straight on to the next open step.
- A later round implements its own plan only, and leaves the earlier rounds' files unchanged.
- The Done summary still tells an updated UI-test plan from one with nothing to add.

And:

- With the setting off, the engine session implements the fixes as it does today.
- A task run behaves as it does today.
- The documentation says that the driver implements a round's fixes, and where the engine session takes over.
