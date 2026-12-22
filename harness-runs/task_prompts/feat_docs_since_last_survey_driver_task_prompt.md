## Goal

Make the run driver's docs phase handle a target list that already holds another run's section, so that a task run with such a list finishes without an engine session.

Today the driver surveys the whole branch only, and hands such a run to the engine session at the docs entry. The engine session surveys only what changed since the branch's last docs survey, takes over the targets an earlier run left open, writes the documents, and then runs every closing step after them.

## Decided

- 2026-12-18, for a user-review round, and now for a task run: a run that follows an earlier docs survey covers every change made since that survey, commits made by hand included, and the whole branch when there was none. It never continues another run's section as its own.
- 2026-12-18: a target that could not be written is closed in the list with its cause and is never tried again, by a later run either.
- 2026-12-13: the docs phase stays best-effort. No failure in it blocks or parks the run.
- 2026-12-22: for the same branch and list, the driver covers the same changes and takes over the same targets as the engine session does, because the engine session keeps its docs phase until it is removed from headless runs.
- 2026-12-04: this work is not released yet, so a run already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Constraints

- A user-review round's docs phase moves to the driver in a later branch and will use these rules, so they hold whichever run an earlier section belongs to and whichever run the new section is for.

## Not this branch's work

- Running a user-review round's docs phase on the driver.
- A committed target list that cannot be read, and a docs phase found switched off while its entry is open. The driver still hands both to the engine session.
- The engine session's docs phase, and the rules it follows.
- The docs catalog run (`/devscene:branch-start-docs-autonomous`).

## Done when

With `execution.scriptDrivenPlanning` and the docs phase on, in a task run, shown by tests with stubbed agents:

- With a list that holds only other runs' sections, the driver surveys what changed since the last survey, adds this run's section after the others, writes and reviews its documents, ticks the docs entry and finishes the run with no engine session.
- Changes that reached the branch only by merging the default branch are not surveyed. When the commit of the last survey is no longer in the branch's history, the whole branch is surveyed.
- Every target an earlier section left open joins this run's section and is closed in the earlier one as moved, in the same commit that adds the section. A target both name gets one entry. Written and skipped targets of earlier sections stay as they were.
- When nothing that changed since the last survey needs a survey, no survey agent runs: targets left open earlier are still taken over and written, and with none the section says there was nothing to write and the docs entry is ticked.
- A survey that finds nothing to write still leaves the targets taken over to be written.
- The writer and the reviewer of a target taken over read the whole branch's changes, and so do those of a document that a review of such a target reported as missed. Every other target's read only what changed since the earlier survey.
- With this run's section standing after another run's, whoever wrote it, the driver continues at its first open target, with no second survey and over the same changes.
- A survey that fails, or a list whose commit is refused, leaves the earlier sections as they were, and the run goes on.
- A stop, a pause, an API overload or a lost session at any point of this leaves no target lost and none listed as open twice. The next launch, in the same run copy or in a fresh checkout, lands the section and the moved targets once.

And:

- The run summary's docs line counts the targets the run took over.
- A list with no section, or with only this run's, is handled as today.
- With the driver switched off, and in a user-review round, the engine session's docs phase behaves as it does today.
- With the docs phase off, a run behaves as it does today.
- The documentation says what the driver does with a list that holds another run's section, and when it still leaves the docs entry to the engine session.
