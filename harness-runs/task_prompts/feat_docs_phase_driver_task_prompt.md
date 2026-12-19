## Goal

Make the run driver write, review and commit the documents on the docs phase's target list, so that a task run with the docs phase on finishes without starting an engine session for it.

Today the driver surveys the branch and commits the target list, then hands off at the docs entry when the list has documents to write. The engine session then writes them and runs every closing step after them.

## Decided

- 2026-12-13: the docs phase stays best-effort. No failure to write, review or commit a document blocks or parks the run.
- 2026-12-18: a target that could not be written is closed in the list with its cause and is never tried again.
- 2026-12-19: the engine session keeps its own docs phase, with the behaviour it has today. It still runs it when the driver is switched off and in every user-review fix run.

## Not this branch's work

- Running the user-review fix run's docs phase on the driver.
- A target list that holds only another run's section. The driver still hands that one to the engine session, because the rules for what changed since an earlier survey move to the driver with the user-review fix run.
- The docs catalog run (`/devscene:branch-start-docs-autonomous`).

## Done when

- With the docs phase on and documents to write, the driver writes and reviews each target, updates the documentation index where one exists, ticks the docs entry and goes on to finish the run with no engine session.
- Each document is committed together with its tick in the list, and with the review files and records that belong to it.
- A document whose review fails is revised and reviewed again, at most three times. If it still fails, it is committed as it is, and its open findings are recorded in a committed file for a person to read.
- A document whose review could not be made is committed as it is, and the cause is recorded in the same way.
- A target that could not be written is closed in the list with its cause, and the next target is written.
- A document whose commit is refused is tried once more. If it is refused again, the target is closed with that cause and the run goes on.
- The content of a skipped document never lands in a later commit, and a skipped update leaves the existing document as it was.
- A document that a review reports as missed joins the list and is written in the same phase.
- An instruction that a docs agent found in the branch's text and reported instead of following is recorded in a committed file.
- A run stopped or paused between two documents goes on at the first open target, with no second survey and no written document written again.
- A run stopped between writing a document and committing it ends, once resumed, with that document committed once, together with its tick.
- A list on which an engine session already wrote some of the targets is continued from its first open target.
- The run summary's docs line tells written, skipped and open targets apart for a list the driver worked through.
- With the driver switched off, and in a user-review fix run, the engine session's docs phase behaves as it does today.
- With the docs phase off, a run behaves as it does today.
