## Goal

Make the run driver run a headless user-review round's Run gates up to its test fixes: the gate rounds and their verdict, the test fix plan with its check, and the round cap.

Today the driver hands a round off at `RG`, and an engine session runs the round's whole Run gates phase.

## Decided

- The driver goes as far as the test fixes. When a round's test fix plan has open findings, an engine session makes those fixes, reviewing each one as it does today, and continues the round from there. Making a round's test fixes on the driver is a later branch.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- Making a round's test fixes, and reviewing them, on the driver.
- The closing steps of a round on the driver: statistics, docs, observations, the digest and the Done summary.
- Running the interactive tests. An unattended round still skips them.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job:

- After the round's UI-test plan update, or after its fixes with `phases.qa` off, the driver runs the round's gates. On a pass it ticks `RG`, and the engine session starts at the next open step without running the gates again.
- On a fail, the driver writes the round's test fix plan, has it checked and commits it, as it does for a task run. The engine session then makes the fixes, reviewing each one, and runs no gate round again whose verdict still holds and writes no plan again that is already committed.
- A plan with nothing it can fix parks the round and offers only routes the flow can carry out. The answer reaches that round's plan writer.
- A fail at the round cap parks the round and names every gate round's log.
- A round's gate runs, test fix plans, plan reviews and parks are its own. Those of a task run on the same branch, and those of an earlier round, are neither read nor changed. A later round starts its gate rounds from round 1.
- An answer from another phase, another round or the task run never reaches this round's agents. One that belongs to the engine session is still there for it.
- A stop, a pause, the kill switch, an API overload, a park or a lost session loses no committed plan and leads to no commit of a half-written one. A gate run in progress is ended as a task run's is. The next launch reuses a finished verdict that still holds, and does not park on the files an unfinished step left behind.
- In a GitHub job, the driver stops cleanly before a step that does not fit the job's remaining time, and the next job continues from there.
- When the gate launcher answers that it cannot run the gates sandboxed, the round hands off at `RG` to the engine session, as a task run does.
- The round's Done summary still says on which gate round the gates passed and how many test fixes landed, counting this round's only.

And:

- With `execution.scriptDrivenPlanning` off, the engine session runs the round's Run gates as it does today.
- A task run's Run gates behave as they do today, with the same files, parks and commits.
- The documentation says that the driver runs a round's gates and its test fix plan, and where the engine session takes over.
