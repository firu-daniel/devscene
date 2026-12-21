## Goal

Make the run driver write a headless user-review round's closing improvement observations and resolve the round's observations ledger entry itself.

Today, once the driver has updated a round's branch statistics, it hands off at the round's observations entry, and the engine session writes the round's observations. The driver already does this step for a task run, but only over that run's own units and review files.

## Decided

- 2026-12-14, for the task run, and now for a round: a script writes the observations file and no agent does. The trip-wires that need judgement are left out on the driver: two reviewers raising the same finding, the same kind of defect across several units, and whether a later round's findings were new or raised again. A unit's review rounds are reported as a count only. The engine session keeps its own rules where it still runs this step.
- The round's closing observations on the driver go under a label that names the round's number. Any text after the number comes from committed files, never from an agent.
- 2026-12-13: the step is best-effort. It never blocks or parks the round because an observation could not be written, and a resume does not retry a resolved step.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The round's docs phase, clarification digest, completion check, Done summary and end-of-run checks on the driver.
- The task run's closing steps.
- Agents reporting observations in their returns.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job, shown by tests with stubbed agents:

- Once the round's statistics entry is resolved, the driver writes the round's closing observations, commits the file with the round's observations entry ticked in one commit, and hands off at the clarification digest entry.
- The round's closing observations sit under the round's label, after the driver's own sections. Every earlier block, the task run's and an earlier round's included, is left as it was.
- Each counted condition produces its entry when it occurs in this round and none when it does not: a unit that needed three or more review rounds (the fix plan, a fix, a test fix plan, a test fix, and the round's Run gates), a phase or reviewer that changed nothing, a commit that changed only an index, and a unit closed without a fix.
- Only this round's units are counted. The task run's units, and an earlier round's, never produce or change an entry, including where they share a unit number or a review folder with this round's.
- Resuming or repeating the step adds no duplicate entry.
- A failed write or commit is logged, the entry is still ticked, and the round goes on.
- A stop, a pause, the kill switch, an API overload or a lost session before the commit leads to no commit of a half-written file. The next launch writes the observations again with no duplicate. After the commit, the next launch does not write them again.
- In a GitHub job, the driver stops cleanly before the step when it does not fit the job's remaining time, and the next job continues from there.
- No committed observation contains a path from the machine that ran it.

And:

- The round's Done summary reports the observations the driver logged, and leaves the bullet out when there were none.
- An engine session that finds the round's observations entry resolved writes no observations and goes on at the clarification digest.
- With `execution.scriptDrivenPlanning` off, the engine session runs the round's observations step as it does today.
- A task run's observations, ledger and commits behave as they do today.
- The documentation says that the driver writes a round's observations, and where the engine session takes over.
