## Goal

Make the run driver carry Phase G's test fix loop through to a passing gate round or a park: fix every open finding of a committed test fix plan, run the gates again, and raise the round-cap park itself.

Today the driver writes, reviews and commits the test fix plan, then hands Phase G to an engine session, which fixes the findings. It also hands over when the gates fail at the round cap, only for that session to raise a park. After this branch, neither case needs an engine session.

## Decided

- The graph-driven run phases are not released to any adopter. A run paused or parked before this change and resumed after it needs no fallback or migration.
- `docs/flow-graph-walker.md` still lists a round that passes on the driver on macOS as owed. The `fix_gates_park_round_naming` run showed it on 2026-12-13: the driver started round 1, the launcher answered `pending`, the round ended in `pass`, and the driver ticked `G` and handed off at `D`. This branch records that, with no figure. The other owed checks stay owed.

## Not this branch's work

- The hand-off to the engine session when the gate launcher answers `in-session`.
- Phase G of the user-review engine.

## Done when

Each is shown by a test on this branch that drives the Run gates graph with a stubbed launcher and stubbed agents:

- After a failed round whose plan has open findings, one drive fixes each finding in the plan's order with one commit per finding, runs the next round's gates, and ticks `G` when they pass. It never hands off at `G`.
- A second failed round gets its own plan, and the loop walks that round's findings, not the first round's.
- A finding whose named test already passes after an earlier fix is closed and recorded as already passing, and the loop goes on. In the other phases' loops, the same return still parks.
- A drive stopped by STOP or PAUSE between two findings resumes at the first open finding, without running the gates again or repeating a committed fix.
- A fix that cannot go on parks naming its finding. The answer reaches that finding's next implementer, and is reported consumed only once the finding's commit lands.
- A `fail` at the round cap parks once, with no new test fix plan and no hand-off. The park names the log of every round that has one, the latest test fix plan, and what has to happen before an answer leads to a fresh gate run.
- After that park is answered, an unchanged tree parks again on the same `fail`. A fresh round that passes ticks `G`.

