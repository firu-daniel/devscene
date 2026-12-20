## Goal

Make the run driver write, review and commit the fix plan of an unattended user-review round.

Today the driver only starts a round, and an engine session does everything from fix planning on.

## Decided

- The driver takes the round up to its committed fix plan. An engine session then continues from implementing the fixes.
- 2026-12-01: a piece of work and its ledger tick land in one commit.
- 2026-12-01: a resume never resets a review loop's limit. The rounds already made count, whatever state was lost.
- 2026-12-04: this work is not released yet, so a round already in progress when this lands needs no migration and no fallback. It may park once on the graph-change question.

## Not this branch's work

- The fixes, the UI-test plan update, Run gates and the closing steps of a round on the driver.
- The docs catalog run.
- The supervised and semi-autonomous user-review flows.

## Done when

With `execution.scriptDrivenPlanning` on, in a headless user-review round, local or in a GitHub job:

- The driver has the fix plan written from the round's own review file, reviewed and committed together with that review file. The engine session starts at implementing the fixes and repeats none of it.
- The architecture review runs in every review round, and the parity review too when `phases.parity` is on. A failed review sends the plan back to the writer with every review file of that round.
- Each review round is committed. Lessons the writer adds are committed before its questions are asked and before any review.
- Five failed review rounds park the round, with a question naming the reviews that failed and their files.
- The writer's questions park the round before any review. The answer reaches the writer, which revises the plan when one exists and writes it otherwise. The five-round limit then starts again.
- A writer or a reviewer that cannot do its work parks the round, with its reason.
- An answer that belongs to another phase of the round is never given to the fix-plan writer, and it is still there for the engine session.
- A later round gets its own fix plan and review files, and leaves the earlier rounds' files unchanged.
- A review with no valid finding still gets a reviewed and committed plan, and the round goes on.
- A stop, a pause, an API overload or a lost session during fix planning loses no committed work. The next launch continues from it and does not write a finished plan again.
- In a GitHub job, fix planning stops cleanly before a step that does not fit the job's remaining time, and the next job continues from there.
- A round relaunched after its fix plan is committed goes straight to its first open step.

And:

- With the setting off, the engine session writes the fix plan as it does today.
- A task run behaves as it does today.
- The documentation says that the driver does a round's fix planning, and where the engine session takes over.
