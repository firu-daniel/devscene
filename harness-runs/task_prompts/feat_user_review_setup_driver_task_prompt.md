## Goal

Make the run driver start an unattended user-review round, and make a round update the UI-test plan even when it skips the QA run.

Today the run driver starts task runs only. An engine session starts every user-review round: it checks that a review file exists, screens the untrusted input, checks the working tree and writes the round's flow-progress ledger. In that ledger one entry covers both the UI-test plan update and the QA run. A headless round skips that entry, so its plan never covers the fixes, and a later QA run from a terminal does not test them.

## Decided

- The driver does the round's start only: the review file check, the round's ledger, the prompt-injection screen, then the working tree check. An engine session then continues the round from fix planning.
- 2026-12-09: the UI-test plan update gets a ledger entry of its own, and the existing QA entry keeps only the QA run. The new entry is skipped when `phases.qa` is `false`, and never because the run is headless.
- 2026-12-09: the split also covers rounds that run with `execution.scriptDrivenPlanning` off, because it is off by default.
- In this branch the engine session runs the UI-test plan update, whether or not the driver started the round.
- 2026-12-04: this work is not released yet, so a user-review ledger written before this change needs no migration and no fallback.

## Not this branch's work

- Fix planning, the fixes, the UI-test plan update, Run gates and the closing steps of a round on the driver.
- The docs catalog run.
- The end-of-run checks at the end of a user-review round.

## Done when

With `execution.scriptDrivenPlanning` on:

- A headless user-review round, local or in a GitHub job, is started by the driver. The engine session then continues at fix planning and repeats none of the start.
- A round with no review file parks with a question naming the missing file, and the answer runs the check again.
- The first round on a branch replaces the task run's ledger with the round's own, and a newer round replaces an older round's. A relaunch of the same round keeps its ledger's entries and recorded settings.
- A replaced ledger's screening records carry over, so a file that already passed and has not changed is not screened again.
- Starting a round does not park on the graph-change question because the previous ledger belonged to a task run or an older round. A graph change within a round still parks.
- The screen covers the task prompt, every review file and every clarification answer. An unsafe file parks the round before any other agent is dispatched.
- A modified tracked file parks the round. An untracked file in the state directory does not, and neither does an edit the screen passed and committed.
- A task run starts and runs as it does today.

With the setting on or off:

- With `phases.qa` on, a headless round updates the UI-test plan for its fixes and commits it, with no dev server or browser, and still skips the QA run.
- The new entry is resolved when the plan was updated, when there was nothing to add, and when the branch has no UI. A question raised by the update parks the round.
- With `phases.qa` off, a round does neither the update nor the QA run.
- The Done summary of a headless round says what happened to the UI-test plan, and that the QA run is still owed from a terminal.
- A round started from a terminal with `phases.qa` on updates the plan and then runs QA, as it does today.
- A round is reported as finished only when the new entry is resolved too.

And:

- With the setting off, the engine session starts a round as it does today.
- The documentation says what the driver does in a user-review round, and that a headless round updates the UI-test plan.
