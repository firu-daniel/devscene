## Goal

Make the run driver make a headless user-review round's test fixes, reviewing each one, so that the driver carries a round's Run gates through to their pass.

Today the driver runs a round's gate rounds and writes its test fix plan, then hands off at `RG` when that plan has open findings, and an engine session makes and reviews the fixes and runs the gates again.

## Decided

- Each test fix of a round is reviewed, as the engine session reviews it today. A task run's test fixes stay unreviewed.
- 2026-12-01: a layer's limit of five failed reviews holds across a stop, as it does for every review loop on the driver. An answer to the park the limit raises starts the count again.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The closing steps of a round on the driver: statistics, docs, observations, the digest and the Done summary.
- Running the interactive tests. An unattended round still skips them.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job:

- When a round's committed test fix plan has open findings, the driver makes each fix, has it reviewed, commits and pushes it, then runs the gates again. On a pass it ticks `RG`, and the engine session starts after the Run gates without repeating any of them.
- A failed review sends the fix back to be made again. A layer that fails five reviews parks the round, naming the fix and its latest review, and the answer reaches that fix's next attempt.
- A fix found already passing closes without a code change, as it does for a task run.
- A fix that cannot be made parks the round with its reason, and the answer reaches that fix's next attempt.
- A fail after the fixes goes on to the next gate round's test fix plan, and a fail at the round cap parks as it does today.
- A round's fixes, their review files, their parks and their answers are its own. Those of a task run on the same branch, and those of an earlier round, are neither read nor changed. A later round's first fix is not taken for an earlier round's.
- A stop, a pause, the kill switch, an API overload, a park or a lost session loses no committed fix and leads to no commit of a half-made one. The next launch makes an unfinished fix again without parking on the edits it left behind, keeps the review count it had, and never makes a committed fix twice.
- In a GitHub job, the driver stops cleanly before a fix that does not fit the job's remaining time, and the next job continues from there.
- When the gate launcher answers that it cannot run the gates sandboxed, the round still hands off at `RG` to the engine session.
- The round's Done summary still says on which gate round the gates passed and how many test fixes landed, counting this round's only.

And:

- With `execution.scriptDrivenPlanning` off, the engine session makes a round's test fixes as it does today.
- A task run's test fixes behave as they do today, with the same files, parks and commits, and no review.
- The documentation says that the driver makes and reviews a round's test fixes, and where the engine session still takes over.
