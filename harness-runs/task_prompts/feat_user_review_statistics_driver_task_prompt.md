## Goal

Give each closing step of a user-review round its own flow-progress ledger entry, and make the run driver update a headless round's branch statistics, so that the round's closing steps can move onto the driver one at a time.

Today a round's ledger ends at one entry, `R5`, and the engine session runs every closing step under it: the post-user-review statistics update, the docs phase, the improvement observations, the clarification digest, the completion check and the Done summary. The docs phase, the observations and the digest have no entry of their own. The task run's ledger already has one entry per closing step, and the driver runs that run's statistics.

## Decided

- 2026-12-13, for the task run, and now for a round: each closing step gets its own entry, in the order the steps run: docs, statistics, observations, digest, then the entry that keeps only the completion check, the flip and the Done summary. An entry ticked means its step is resolved: written, nothing to write, or failed with the cause logged. A closing step never blocks the round, and a resume does not repeat a resolved step. `phases.docs` set to `false` seeds the docs entry `[-]`.
- The driver runs only the statistics update here. The engine session runs every other closing step, from the first open entry, on both paths.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The round's docs phase, improvement observations, clarification digest, completion check, Done summary and end-of-run checks on the driver.
- The task run's closing steps.
- Running the interactive tests. An unattended round still skips them.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job:

- A new round's ledger has one entry per closing step, in run order. Its docs entry is `[-]` with `phases.docs` off, and open with it on.
- Once the Run gates pass and the docs entry is resolved or `[-]`, the driver updates the branch statistics with the round's user reviews counted. It then commits and pushes the file with its entry ticked in one commit, and hands off at the observations entry.
- When the statistics cannot be written, the driver logs the cause, ticks the entry, commits no file and goes on. The round does not park.
- With the docs entry open, the driver hands off at it, and the engine session runs the docs phase and goes on from there.
- The engine session starts at the entry the driver handed off at and runs every later closing step, ticking each one's entry. It does not repeat the statistics, and it still ends with the Done summary.
- A stop, a pause, the kill switch, an API overload or a lost session before the statistics commit leads to no commit of a half-written file. The next launch writes the file again. After the commit, the next launch does not write it again.
- In a GitHub job, the driver stops cleanly before the statistics update when it does not fit the job's remaining time, and the next job continues from there.
- The round's Done summary still reports the statistics update, or says that none was written and why.

And:

- With `execution.scriptDrivenPlanning` off, the engine session runs every closing step of a round, ticking each one's entry, and resumes from the first open one.
- A task run's closing steps, ledger and commits behave as they do today.
- The documentation names each closing entry of a round, says which step the driver runs, and says where the engine session takes over.
