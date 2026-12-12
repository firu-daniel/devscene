## Goal

A Run gates round the run driver launches gives the same verdict as one an engine session launches on the same tree, and a finished verdict is collected rather than run again when the only commits since are to the state directory.

- **Environment:** the driver starts the gates with its own Python environment, so the `devscene-flow-host` tests import the main checkout's flow host instead of the branch's. On a branch that changes the flow host, the round can end `fail` for a failure the branch does not have. Since *Feat driver test fix plan*, the driver goes from a `fail` straight to writing a test fix plan, so a false `fail` now gets a plan, or a `fixable: 0` park that every later round would raise again.
- **Reuse:** the launcher treats a finished verdict as out of date as soon as HEAD moves, even when the new commit touches only the state directory. The driver already makes such a commit at the end of every drive (its improvement observations), so the whole suite runs again wherever the same round is entered a second time: on a resume after a park that left no test fix plan index, and at the round-cap hand-off, where the engine session's G.1 should collect the driver's verdict.
- **Evidence:** a run that replaces an earlier finished run of the same label keeps that run's log and verdict, so the earlier failure can still be diagnosed.

The environment and the reuse land together: with only the reuse fixed, a false `fail` would be collected again instead of being corrected by a second run.

This comes before **Test fix loop on the driver (G.4, G.5)**.

## Decided

- **Run history** (2026-12-11), from before *Feat driver test fix plan* was merged, when the driver handed off at `G` on every `fail`. On *Chore run gates round end best effort*, *Feat test fix plan on driver* and *Feat driver test fix plan*, the driver's round 1 ended `fail`, and the engine session ran round 1 again in full (about 45 minutes).
  - On *Feat driver test fix plan*, the driver's run failed gate 13j in 3 s on import errors naming the main checkout's `scripts/python/devscene-flow-host/src`. The engine session's run passed 13j. Only an observations commit separated the two.
  - On *Feat test fix plan on driver* the second run passed too. The first run's log was overwritten, so its cause is not known.
  - On *Chore run gates round end best effort* the second run failed gate 4 on a separate cause, fixed since by *Fix seatbelt tests credential lstat*.

## Constraints

- Everything this adds to a round works inside an unattended run: nothing the autonomous permission profile or the sandbox refuses, and no file deletion outside the round's own lane files.
- Gates never run unsandboxed.

## Not this branch's work

- **Improvement observations (Override I)**: what the driver records, and when it commits it, stays as it is.

## Done when

Each is shown by a test on this branch, with no real driver run needed:

- With the flow host's Python variables set in the driver's environment, the launcher the driver starts receives none of them, and the rest of the environment still reaches it.
- After a finished `pass` or `fail`, a commit that touches only the state directory leaves the verdict reusable: the same label answers it and starts no run.
- After a finished verdict, a commit or an uncommitted change outside the state directory still starts a new run.
- When a new run replaces a finished one of the same label, the earlier run's log and verdict are still readable.
