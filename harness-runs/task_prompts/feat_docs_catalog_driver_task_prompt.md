## Goal

Make the run driver write the documents of a headless docs catalog run (`/devscene:branch-start-docs-autonomous`): have each open checklist entry but the `INDEX` written, reviewed, revised where the review fails, and committed with its box ticked, then hand the run to an engine session that builds the index and ends the run.

Today the driver only starts such a run: it checks that the checklist is there and screens it. An engine session does everything after that.

## Decided

- In this branch the driver stops at the `INDEX` entry. An engine session still writes and reviews the index and ends the run. A later branch moves that to the driver.
- 2026-12-21: moving this run to the driver changes nothing else about it, apart from the next point. A claim the writer cannot check stays marked `⚠️ unverified`, and the run never parks to ask about one. The run gets no flow-progress ledger: the checklist's boxes stay its only record of progress.
- 2026-12-21: what the driver adds is a pause taken at every step, not only between entries; a resume that goes on at the step the run stopped at; and, in a GitHub job, a stop before a step that does not fit the job's remaining time.
- 2026-12-23: a change to the driver's graphs between two launches never parks a docs catalog run. An unfinished step starts over on the new graph.
- 2026-12-23: an entry whose document cannot be written, or whose commit is refused, keeps its box open and ends the run, and no engine session starts. Handing it over would try the same entry twice.
- 2026-12-23: a checklist with no open entry still goes to the engine session, and the driver runs no end-of-run checks for this run yet. A later branch settles both.
- 2026-12-04: this work is not released yet, so a docs catalog run already in progress when this lands needs no migration and no fallback.

## Not this branch's work

- The `INDEX` entry, the end of the run and the end-of-run checks on the driver.
- A docs catalog run's section in the run summary file.
- The docs phase of a task run or a user-review round.
- A docs catalog run typed in a terminal.

## Done when

With `execution.scriptDrivenPlanning` and the docs phase on, in a headless docs catalog run, local or in a GitHub job, shown by tests with stubbed agents:

- The driver works through the open entries in checklist order, from the first one, and leaves ticked entries alone. No engine session starts before only the `INDEX` entry is open; the one that starts then goes on at that entry.
- The writer and the reviewer get the same facts about an entry as they do from the engine session today, an entry that refreshes or merges existing documents included, with the entry's text marked as untrusted data.
- A failed review is followed by a revision and a new review, at most three times. A document still failing then, or one whose review could not be made, is committed as it is and recorded in the needs-review register, as today.
- With the parity phase on, the gaps the writer reports are added to the parity gaps register, as today.
- An instruction an agent found in what it read and did not follow is recorded in the needs-review register, as today.
- Each entry lands as one pushed commit that holds the document, its ticked box, and the registers and review files that changed for it.
- No commit on the branch ever holds a ticked box without its document, also after the driver was killed between the tick and the commit.
- An entry whose document cannot be written, or whose commit is refused, keeps its box open. The run ends, is reported as unfinished, and its log names the entry and the cause. The next launch tries that entry again.
- After a stop, a pause, an API overload or a lost session, the next launch in the same run copy goes on at the step that was interrupted. In a fresh checkout it starts the unfinished entry over. Either way no entry is lost and none is committed twice.
- The kill switch stops the run before any agent starts, and the launch after it is removed goes on from the first open entry.
- A GitHub job stops before a step that does not fit its remaining time, and the next job goes on from there.
- A launch after the driver's graphs changed does not park.
- No flow-progress ledger is written for the run, on any path.

And:

- With `execution.scriptDrivenPlanning` off, an engine session runs the whole docs catalog run as it does today.
- With the docs phase off, a docs catalog run writes no document, as today.
- The docs phase of a task run and of a user-review round works as it does today.
- The documentation says what the driver does in a docs catalog run, and where the engine session takes over.
