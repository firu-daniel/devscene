## Goal

Make the run driver finish a headless docs catalog run (`/devscene:branch-start-docs-autonomous`): have the checklist's `INDEX` entry written, reviewed, revised where the review fails, and committed with its box ticked, then run the configured end-of-run checks and end the run, so that no engine session starts.

Today the driver writes every other entry and then hands the run to an engine session, which builds the index and ends the run. No end-of-run check runs for a docs catalog run.

## Decided

- 2026-12-21: moving this run to the driver changes nothing else about it, apart from what the points below say. A claim the writer cannot check stays marked `⚠️ unverified`, and the run never parks to ask about one. The run gets no flow-progress ledger: the checklist's boxes stay its only record of progress.
- 2026-12-20: a docs catalog run the driver finishes ends with the configured end-of-run checks, because it commits documents after which nothing else checks the tree.
- 2026-12-23: a check that still fails after its fix parks the run with a question, as it does in a task run and in a user-review round.
- 2026-12-23: an index that cannot be written, or whose commit is refused, keeps its box open and ends the run as unfinished, as every other entry does.
- 2026-12-23: the checklist's final entry must be the `INDEX`. When it is another document, that entry stays open and the run ends as unfinished, with the cause in the log. No index is written in its place.
- 2026-12-23: a change to the driver's graphs between two launches never parks a docs catalog run.
- 2026-12-04: this work is not released yet, so a docs catalog run already in progress when this lands needs no migration and no fallback. A hand-off to an engine session that no run reaches any more is removed, with the text that serves it.

## Not this branch's work

- A docs catalog run's section in the run summary file. A later branch adds it.
- End-of-run checks for a docs catalog run that an engine session runs.
- The docs phase and the documentation index of a task run or a user-review round.
- A docs catalog run typed in a terminal.

## Done when

With `execution.scriptDrivenPlanning` and the docs phase on, in a headless docs catalog run, local or in a GitHub job, shown by tests with stubbed agents:

- Once every other entry is ticked, the driver has the index written, reviewed and committed, and the run is reported as completed. No engine session starts on any path of the run.
- While any other entry is open, no index is written.
- The writer and the reviewer of the index get the same facts as they do from the engine session today, the parity gaps with the parity phase on alone, and the needs-review register.
- A failed review of the index, a review that could not be made, and an instruction an agent found and did not follow are handled as they are for every other entry.
- The index lands as one pushed commit that holds the document, its ticked box, and the registers and review files that changed for it. No commit ever holds the ticked box without the index, also after the driver was killed between the tick and the commit.
- An index that could not be written or committed is tried again by the next launch.
- After a stop, a pause, an API overload, a lost session or a job out of time in the middle of the index, the next launch goes on as it does for every other entry. The index is neither lost nor committed twice.
- The end-of-run checks run after the last box is ticked, over the tree the run ends with, and what a fix changed is committed and pushed. They do not run while an entry is open.
- A check that still fails parks the run. After the answer, the next launch runs the checks again and starts no docs agent.
- A run that ends for any reason after the last box is ticked and before the configured checks have passed is not reported as completed. The next launch runs the checks, starts no docs agent, and neither parks on nor loses what an interrupted fix had changed.
- A launch on a checklist with no open entry runs the checks and completes, with no docs agent.
- With no check configured, a run whose boxes are all ticked is completed.
- A launch after the driver's graphs changed does not park.
- No flow-progress ledger is written for the run, on any path.

And:

- With `execution.scriptDrivenPlanning` off, an engine session runs the whole docs catalog run as it does today, and a finished checklist makes that run completed, whatever checks are configured.
- With the docs phase off, a docs catalog run writes no document and is not reported as completed while an entry is open, as today. That includes a phase the driver finds off in the middle of a run.
- Task runs and user-review rounds, their end-of-run checks included, work as they do today.
- The documentation, the configuration reference included, says that the driver runs a docs catalog run from start to end and that such a run gets the end-of-run checks. No description of the removed hand-off is left where it describes current behaviour.
