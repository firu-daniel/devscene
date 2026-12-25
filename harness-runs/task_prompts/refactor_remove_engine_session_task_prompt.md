## Goal

Remove the engine session from headless runs: the code and prompts with which the watcher starts an agent session of its own, and the text that only such a session reads.

An engine session was one agent session that carried a whole headless run, or the rest of one after the run driver. No launch reaches it any more: a launch whose driver cannot start is refused, and the driver's only hand-off is `next: done`. What is left is unused, and it still describes a second way for a run to go.

## Decided

- 2026-12-19: there is no fallback to an engine session, and no setting that brings one back.
- 2026-12-19: the autonomous flows a person types in a terminal keep their session, and so do the supervised and semi-autonomous flows. The commands and instructions they read stay.
- 2026-12-25: a driver that answers with a ledger entry instead of `done` is a failed run, on every engine. On a docs catalog run it already is.
- This work is unreleased. No fallback, setting or migration keeps the old behaviour.

## Constraints

- Run analytics records already committed count some sessions as engine sessions. They must stay readable and keep their figures.
- Dated decisions and research documents keep their text.

## Not this branch's work

- Changing how a flow typed in a terminal runs, or shortening its instructions beyond the text only a headless engine session reads. A later branch has those flows walk the graphs.
- New behaviour for a refused launch or for its resume.

## Done when

- The watcher starts no agent session itself, on any engine, fresh or resumed, locally or in a GitHub job. The driver starts every agent session of a headless run.
- The watcher holds no prompt for an agent session, and no code or setting that served only the engine session.
- When the driver answers with a ledger entry instead of `done`, no session starts, the run is recorded as `failed`, and the log says what the driver answered.
- The sessions the driver starts get the same permission profile, flags, directories and environment as today.
- Parks, answers, pauses, resumes, refused launches, STOP, the kill switch, the usage gate, the stall watchdog, the time limit of a GitHub job, and the run analytics behave as today.
- The plugin's commands and instructions hold no text that only a headless engine session would read. A flow typed in a terminal still finds every step it needs, also on a branch where the run driver already did part of the work.
- The documentation and the comments describe a headless run without an engine session. Where they mean the session of a flow typed in a terminal, they say so.
- What the tests check today is still checked wherever the behaviour still exists. A test goes only where the behaviour it covers is gone.
