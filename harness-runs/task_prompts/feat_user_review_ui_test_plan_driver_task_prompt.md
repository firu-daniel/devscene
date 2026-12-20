## Goal

Make the run driver update the UI-test plan for the fixes of an unattended user-review round.

Today the driver stops once the fixes are committed, and an engine session does everything from the UI-test plan update on.

## Decided

- The driver takes the round through the plan update. An engine session then continues from the round's next open step.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- Running the interactive tests. An unattended round still skips them.
- Run gates and the closing steps of a round on the driver.
- The docs catalog run.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` and `phases.qa` on, in a headless user-review round, local or in a GitHub job:

- After the round's last fix, the driver has the UI-test plan updated for that round's fixes, then commits and pushes it. The engine session starts at the next open step and does not repeat the update.
- A branch with no UI-test plan gets one when the fixes bring in UI. When the branch renders no UI, the step finishes with no plan.
- An update with nothing to add leaves the plan unchanged and finishes the step.
- The Done summary still says which of these happened: the plan was updated, there was nothing to add, the branch renders no UI, or the phase is off. Finishing the step with nothing to add never reads as an update.
- When the writer has questions, the plan changes it already made are committed, and the round parks with every question. The answers reach the writer at the next launch.
- A writer that cannot do its work parks the round, with its reason.
- An answer from another phase or another round never reaches the writer. One that belongs to the engine session is still there for it.
- A stop, a pause, an API overload, a park or a lost session loses no committed update and leads to no commit of a half-written one. The next launch does an unfinished update again, does not park on the edits it left behind, and does not repeat a finished one.
- With no unfinished work, a modified tracked file still parks the round at its start.
- In a GitHub job, the driver stops cleanly before an update that does not fit the job's remaining time, and the next job continues from there.
- A later round updates the plan for its own fixes, and its Done summary speaks of that round only.

And:

- With `phases.qa` off, the round goes from the fixes straight on to the next open step, with no writer started.
- With `execution.scriptDrivenPlanning` off, the engine session updates the plan as it does today.
- A task run behaves as it does today.
- The documentation says that the driver updates a round's UI-test plan, and where the engine session takes over.
