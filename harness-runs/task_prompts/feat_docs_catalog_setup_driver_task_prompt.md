## Goal

Make the run driver start a headless docs catalog run (`/devscene:branch-start-docs-autonomous`): check that the branch's checklist is there and run the prompt-injection screen over it, then hand the run to an engine session that goes on at the first open checklist entry.

Today the run driver starts task runs and user-review rounds only. An engine session runs a docs catalog run from its first check to its last document.

## Decided

- In this branch the driver does the run's start only. An engine session still writes, reviews and commits the documents, builds the index and ends the run. A later branch moves that work to the driver.
- 2026-12-21: moving this run to the driver changes nothing else about it. A claim the writer cannot check stays marked `⚠️ unverified`, and the run never parks to ask about one. The run gets no flow-progress ledger: the checklist's boxes stay its only record of progress.
- The screen is the one step that parks this run, as today: on an unsafe checklist, and when the screen itself cannot be completed.
- 2026-12-23: a change to the driver's graphs between two launches never parks a docs catalog run. An unfinished step starts over on the new graph, because the checklist alone says what is done and no work is lost.
- 2026-12-23: a checklist with no open entry still goes to the engine session, and the driver runs no end-of-run checks for this run yet. A later branch settles both.
- 2026-12-04: this work is not released yet, so a docs catalog run already in progress when this lands needs no migration and no fallback.

## Not this branch's work

- The documents, their reviews and commits, the index and the end of the run on the driver.
- A docs catalog run's section in the run summary file.
- The docs phase of a task run or a user-review round.
- A docs catalog run typed in a terminal.

## Done when

With `execution.scriptDrivenPlanning` and the docs phase on, in a headless docs catalog run, local or in a GitHub job, shown by tests with stubbed agents:

- The driver starts the run. The engine session then goes on at the first open checklist entry and repeats neither the checklist check nor the screen.
- The screen covers the checklist at every launch, a resume included. An unsafe checklist parks the run before any other agent starts, and an answer to that park has the checklist screened again.
- An edit to the checklist that passes the screen is committed, as today.
- A missing checklist stops the run with the missing file named in its log. No agent starts and no question is asked.
- No flow-progress ledger is written for the run, on any path.
- A stop, a pause, the kill switch, an API overload or a lost session during the start leaves the checklist as it was. The next launch, in the same run copy or in a fresh checkout, makes the start again and goes on at the first open entry.
- A launch after the driver's graphs changed does not park.
- A run whose engine session ends with entries still open is reported as unfinished, and one with every box ticked as completed, as today.

And:

- With `execution.scriptDrivenPlanning` off, an engine session runs the whole docs catalog run as it does today.
- With the docs phase off, a docs catalog run writes no document, as today.
- Task runs and user-review rounds start and run as they do today.
- The documentation says what the driver does in a docs catalog run, and where the engine session takes over.
