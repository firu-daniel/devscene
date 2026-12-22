## Goal

Make the run driver write a headless user-review round's clarification digest and resolve the round's digest ledger entry itself.

Today, once the driver has written a round's closing observations, it hands off at the round's digest entry, and the engine session writes the digest. The driver already does this step for a task run.

## Decided

- 2026-12-14, for the task run, and now for a round: a script writes the digest and no agent does. The driver's blocks quote the question and answer files word for word, with only this machine's own paths rewritten, and have no "carries beyond this branch" line. The engine session keeps its own block format where it still runs this step.
- The digest stays one file per branch. A round adds a block only for a question whose number has none yet, and never changes a block already there, whoever wrote it.
- 2026-12-13: the step is best-effort. It never blocks or parks the round because the digest could not be written or committed, and a resume does not retry a resolved step.
- 2026-12-22: the round's working tree check does not park on a digest that an unfinished digest step left uncommitted, because every stop in the middle of the step would then need a person. The accepted cost is that a person's uncommitted edit of that file cannot be told from the step's own. Outside an unfinished digest step, a modified digest still parks the round.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The round's docs phase, completion check, Done summary beyond its digest bullet, and end-of-run checks on the driver.
- The task run's closing steps.
- How question files are numbered. A round whose run copy was recreated can number its questions from 1 again, and a number that already has a block gets no second one, as today.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job, shown by tests with stubbed agents:

- Once the round's observations entry is resolved, the driver writes the digest, commits the file with the round's digest entry ticked in one commit, and hands off at the round's last entry.
- Every question of the branch that has no block yet gets one, whether it is still in the branch's clarification directory or already archived, and whether or not it has an answer.
- Every block already in the file, the task run's, an earlier round's and an engine session's included, is left as it was.
- With no question to add, no digest is committed, the entry is ticked alone, and the round goes on.
- Resuming or repeating the step adds no duplicate block.
- A failed write or commit is logged, the entry is still ticked, and the round goes on.
- A stop, a pause, the kill switch, an API overload or a lost session before the commit leads to no commit of a half-written digest. The next launch, in the same run copy or in a fresh checkout, does not park on what was left behind, and commits each missing block once. After the commit, the next launch does not write the digest again.
- In a GitHub job, the driver stops cleanly before the step when it does not fit the job's remaining time, and the next job continues from there.
- No block the driver adds contains a path from the machine that ran it.

And:

- The round's Done summary reports how many clarifications the driver digested in this round, and leaves the bullet out when there were none.
- An engine session that finds the round's digest entry resolved writes no digest and goes on at the completion check.
- With `execution.scriptDrivenPlanning` off, the engine session runs the round's digest step as it does today.
- A task run's digest, ledger and commits behave as they do today.
- The documentation says that the driver writes a round's digest, and where the engine session takes over.
