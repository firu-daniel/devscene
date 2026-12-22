## Goal

Make the run driver finish a headless user-review round itself: run the round's completion check, commit the round's run summary section together with the round's last ledger entry ticked, then run the repository's end-of-run checks, so that no engine session starts after the driver.

Today the driver hands off at the round's last entry, and the watcher starts an engine session only to check the ledger and to write and commit the section. The configured end-of-run checks never run for a round. The driver already does all of this for a task run.

## Decided

- 2026-12-16, for the task run, and now for a round: the section and the last entry's tick land in one commit. Writing or committing the section is best-effort: a failure is logged and the entry is still ticked, never parked. Only a failed completion check leaves the entry open, and it parks the round.
- 2026-12-15: a script writes the section and no agent does. A section already in the file is never changed, whoever wrote it.
- 2026-12-19, for the task run, and now for a round: the end-of-run checks run after every other step that writes a file on the branch. The checks, their fixes and the scripts they run come from the main checkout only. A finding is fixed, or the run parks; it is never only reported.
- 2026-12-22: a round that an engine session finishes gets no end-of-run checks, as for a task run, because the engine session is removed from headless runs later.
- 2026-12-22: the round's working tree check does not park on changes that an unfinished end-of-run step left uncommitted, nor on an edit a person made to answer that step's question, because every such stop would then need a person again. The accepted cost is that another uncommitted edit made at that point cannot be told from them.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The round's docs phase on the driver. A round whose docs entry is open still goes to the engine session there, which finishes the round.
- What the round's section says, and where it is shown.
- The task run's completion step and end-of-run checks.
- A docs catalog run.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job, shown by tests with stubbed agents:

- Once the round's digest entry is resolved, the driver runs the completion check, commits the round's section with the last entry ticked in one commit, and pushes it. The watcher launches no engine session, and the run is reported as completed.
- A round with another entry still open, or whose recorded phase settings differ from the live ones, leaves the last entry open, writes no section and parks with a question that says what is unresolved. Once that is answered, the check runs again.
- A section that cannot be written, or whose commit is refused, is logged, and the last entry is still ticked. Nothing left behind parks a later round's launch.
- The task run's section and earlier rounds' sections stay byte for byte as they were, and resuming or repeating the step adds no second section.
- A stop, a pause, the kill switch, an API overload or a lost session before the commit leaves the last entry open on the branch. The next launch, in the same run copy or in a fresh checkout, does not park on what was left behind, and lands the section and the tick once.
- In a GitHub job, the driver stops cleanly before the step when it does not fit the job's remaining time, and the next job continues from there.

With end-of-run checks configured as well:

- A round whose branch fails a check ends with the check's fix committed and every check passing over the tree the round ends with. That includes a finding in the round's section and in the records the driver commits as its drive ends.
- A check that still fails after its fix, or that cannot be run, parks the round. Once that is answered, the checks run again, and the round finishes only when they pass.
- A round that parked or stopped with its ledger finished and the checks still owed is not reported as completed, and its next launch runs the checks.
- A round stopped between a fix and its commit ends, once resumed, with the fix committed once, and does not park on the uncommitted fix.

And:

- With no check configured, a round ends after its last entry and no check runs.
- With `execution.scriptDrivenPlanning` off, the engine session finishes a round as it does today.
- A task run's completion, summary, end-of-run checks and commits behave as they do today.
- The documentation says that the driver finishes a round, when a round gets the end-of-run checks, and when an engine session still takes over.
