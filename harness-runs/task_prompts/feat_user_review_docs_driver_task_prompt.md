## Goal

Make the run driver run a headless user-review round's docs phase itself: survey what changed, record the targets in the round's own section of the target list, write, review and commit each document, and tick the round's docs entry, so that no engine session starts for it.

Today the driver hands a round to the engine session at its docs entry. That session then runs every closing step of the round as well, and the round ends without the configured end-of-run checks. The driver already runs the whole docs phase for a task run, including one whose list holds another run's section.

## Decided

- 2026-12-18: a round's docs phase covers every change made since the branch's last docs survey, commits made by hand included, and the whole branch when there was none. It never continues another run's section as its own.
- 2026-12-18: a target that could not be written is closed in the list with its cause and is never tried again, by a later run either.
- 2026-12-13, for the task run, and now for a round: the docs phase is best-effort. No failure in it blocks or parks the round.
- 2026-12-22: for the same branch and list, the driver covers the same changes and takes over the same targets as the engine session does, because the engine session keeps its docs phase until it is removed from headless runs.
- 2026-12-22: the round's working tree check does not park on a document, a target list or a docs record that an unfinished docs step left modified, because every stop in the middle of a document would then need a person. The accepted cost is that a person's uncommitted edit of those files made at that point cannot be told from the step's own.
- 2026-12-22: a round that an engine session finishes gets no end-of-run checks, because the engine session is removed from headless runs later.
- 2026-12-23: a committed target list that cannot be read, and a docs phase found switched off while the round's docs entry is open, still go to the engine session at that entry, as for a task run. A later branch settles both.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- What the task run's docs phase does.
- The engine session's docs phase, and the rules it follows for the survey and the target list.
- The docs catalog run (`/devscene:branch-start-docs-autonomous`).
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` and the docs phase on, in a headless user-review round, local or in a GitHub job, shown by tests with stubbed agents:

- Once the round's gates have passed, the driver surveys the changes, adds the round's section after the earlier ones, has each document written and reviewed, commits each one with its tick in the list, updates the documentation index where one exists, and ticks the round's docs entry. It then goes on to the round's other closing steps and the end-of-run checks, and the round is reported as completed with no engine session.
- After a task run or an earlier round that made a docs survey, only what changed since the last survey is surveyed. With no earlier survey on the branch, the whole branch is.
- Every target the task run or an earlier round left open joins the round's section and is closed in the earlier one as moved. Everything else in the earlier sections stays as it was.
- When nothing that changed needs a survey, no survey agent runs. Targets left open earlier are still written, and with none the docs entry is ticked.
- With the round's own section already in the committed list, whoever wrote it, the driver continues at its first open target with no second survey.
- A survey that fails, a list or a document whose commit is refused, and a document that cannot be written are logged, and the round goes on with its docs entry ticked. Nothing left behind parks a later launch.
- A stop, a pause, the kill switch, an API overload or a lost session at any point of the docs phase leaves the docs entry open on the branch. The next launch, in the same run copy or in a fresh checkout, does not park on what the docs phase left behind, loses no target, adds the section once and commits each document once.
- A tracked file left modified when no step of the round is unfinished still parks the launch, as today.
- In a GitHub job, the driver stops cleanly before a docs step that does not fit the job's remaining time, and the next job continues from there.
- A committed list that cannot be read, and a docs phase found switched off while the docs entry is open, hand the round to the engine session at that entry, with the list unchanged.

And:

- The round's section of the run summary counts the documents the driver wrote, skipped and left open.
- With the docs phase off, a round skips its docs entry and ends as it does today.
- With `execution.scriptDrivenPlanning` off, the engine session runs a round's docs phase as it does today.
- A task run's docs phase, its commits and its section behave as they do today.
- The documentation says that the driver runs a round's docs phase, and when an engine session still takes a round over.
