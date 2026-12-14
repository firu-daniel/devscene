## Goal

Make the run driver record a task run's improvement observations from the start of the run to its end, and resolve the run's improvement-observations ledger entry itself.

Today the driver holds what it notices in memory and writes it when a drive ends, so a killed drive loses it. The engine session still runs the closing observations step, although it sees only the end of a run. The driver's own part is hard to read: on `feat_phase_d_statistics_driver` it wrote one entry for nearly every agent session that had a refused call, each headed as a planning problem although most came from later phases.

## Decided

- The observations file is created at the start of the run. When a node finishes, agent or function, its observations are added to the file before the next step starts. The file is committed when the drive ends, whether the run finished, parked, paused, stopped on time or failed, and not after each node.
- A script does all the writing. No agent writes or edits the file on the driver path, and no agent is dispatched for this step.
- Losing the uncommitted observations of a GitHub job killed mid-drive is accepted.
- On the driver path the closing step reports only what can be counted or read from committed files and agent returns: a unit that needed three or more review rounds (the count only), a phase or reviewer that changed nothing, work redone after a resume, commits that changed only an index, units closed without a fix, and the conventions documents the plan writer reported as stale or missing.
- On the driver path these are dropped, because they need judgement: two reviewers raising the same finding, the same kind of defect across several units, and whether a later round's findings were new or raised again. The engine session keeps its own rules where it still runs this step.
- The step stays best-effort: it never blocks or parks a run because an observation could not be written, and a resume does not retry a failed one.
- What is noticed after the step's entry is ticked still reaches the file when the drive ends.
- Nothing needs to support a run already in progress when this merges.
- The `feat_phase_d_statistics_driver` run of 2026-12-14 was the first where the driver fixed failing tests with committed changes: gate round 1 failed, its two findings were each fixed in a test file, and round 2 passed. `docs/flow-graph-walker.md` records this, with no figure.

## Not this branch's work

- Letting agents report observations of their own in their returns.
- The clarification digest, the completion check and the Done summary.
- The user-review engine's closing phase.

## Done when

Shown by tests on this branch, with stubbed agents:

- A new run has its observations file before its first agent starts.
- After a node with an observation finishes, the file on disk holds it while the drive is still running, and a drive killed at that point loses none of it: the next drive keeps and commits it once.
- Observations from reviewers running at the same time are all kept.
- A drive that parks, pauses, stops on time or fails commits what it recorded.
- After the branch statistics are resolved, the same drive writes the closing observations, commits them with their entry ticked, and hands off at the clarification digest.
- Each counted condition above produces its entry when it occurs and none when it does not, and resuming or repeating the step adds no duplicate.
- Staleness the plan writer reported appears in the file even when planning ran in an earlier drive.
- Refused calls give one entry per drive with a count per agent, not one entry per session.
- No heading calls a later phase's problem a planning problem.
- A failed write or commit is logged, the entry is still ticked, and the run goes on.
- No committed observation contains a path from the machine that ran it.

Holding in the instructions:

- An engine session that finds the observations entry resolved writes no observations, and one that finds it open runs the step as it does today.
- No text still says that the driver writes observations only during planning or only when a drive ends, or that a missing file means nothing was observed on a driver run.

