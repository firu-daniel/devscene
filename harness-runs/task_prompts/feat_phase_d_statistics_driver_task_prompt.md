## Goal

Give each step of the task engine's Phase D its own flow-progress ledger entry, and make the run driver write the branch statistics, so that a finished step is never repeated on a resume or after a hand-off.

Today the docs phase, the branch statistics, the improvement observations, the clarification digest and the completion check with its Done summary all share the entry `D`. A pause in Phase D runs all of them again, and the driver cannot take over one step without the engine session repeating it.

## Decided

- Phase D gets five entries, in the order the steps run: docs phase, branch statistics, improvement observations, clarification digest, then `D`. `D` stays the last entry and covers only the completion check, its own flip and the Done summary.
- The entries hold on every path that keeps this ledger: the run driver and the engine session.
- A ticked docs, statistics, observations or digest entry means the step is resolved: it wrote its artifact, had nothing to write, or failed and logged why. None of these steps ever blocks the run, and a resume does not retry one that failed.
- With `phases.docs` `false`, the docs entry is seeded `[-]`, as the parity and QA entries are for their flags.
- The run driver owns the statistics entry. It hands off to the engine session at the first Phase D entry it does not own: the docs entry when `phases.docs` is on, the observations entry otherwise.
- A ledger created before this change needs no fallback or migration.
- `docs/flow-graph-walker.md` still lists a driver walk of G.2 and G.3, and a `fixable: 0` park answered in answer mode, as owed. The `fix_run_analytics_driver_time` run showed both on 2026-12-13. Round 1 failed, the driver committed a test fix plan with nothing fixable and parked, and after the answer it rewrote the plan in answer mode. Round 2 failed, and its plan was revised once after the architecture review and committed. Its one finding was closed as already passing with no code change, and round 3 passed on the driver. The same run also walked A2's `FAIL` path on the driver. This branch records these, with no figure. A round-cap park raised by the driver and the other owed checks stay owed.

## Not this branch's work

- Moving the docs phase, the observations, the digest, or the completion check and Done summary onto the driver.
- The user-review engine's `R5` entry.

## Done when

Shown by tests on this branch, with stubbed agents:

- A new task ledger carries the five entries in order, with the docs entry `[-]` when `phases.docs` is `false` and `[ ]` when it is `true`.
- After the Run gates pass with `phases.docs` `false`, one drive writes the statistics, commits and pushes them with their entry ticked in the same commit, and hands off at the observations entry.
- With `phases.docs` `true`, the drive hands off at the docs entry and writes no statistics. Once the docs entry is ticked, the next drive writes them.
- When the statistics writer reports that it wrote nothing, or its return keeps failing its check, the cause is logged, no statistics file is committed, the entry is ticked, and the drive goes on without parking.
- A drive stopped after the statistics commit resumes at the next open entry without dispatching the writer again.
- A run whose ledger has any of the five entries open is not reported as finished, and a GitHub run's progress comment shows its last phase as done only when all five are resolved.

Holding in the instructions the engine session follows:

- Each Phase D step ticks its own entry, and a session that enters Phase D starts at the first open one.
- The completion check covers the four entries before `D`.
- The Done summary states the success rate and the statistics path when the driver wrote the statistics, and says so when none were written.
- No instruction still says that one of these steps has no ledger entry in the task engine, while the user-review engine's instructions still describe its single `R5`.

