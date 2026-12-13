## Goal

Fix the run analytics so that the wall time is the run's whole working time and the slowest sub-agent is picked from every agent the run used, whether the run driver or an engine session started it.

Today wall time only adds up the time a Claude session was open. Work the run driver does with no session open is missing, most visibly the gate rounds. The slowest sub-agent is picked only from agents dispatched inside a session, so the agents the driver starts as sessions of their own are never considered.

## Decided

- **Wall time is the time from the run's start to its completion, minus the time it was stopped.** It includes agent sessions, function nodes, gate rounds and the time between them. A run that starts at 10:00, completes at 13:00 and parked twice for 30 minutes has a wall time of 2h.
- Time parked, waiting for an answer, is stopped time. So is time paused, whether a person or a usage limit paused the run.
- In the `feat_test_fix_loop_driver` run on 2026-12-13, the report showed a wall time of 1h12m. The run went from 10:27 to 13:05 with one park of about 31 minutes, so it should have shown about 2h06m; the missing time was mostly a 48-minute gate round. It named the statistics writer as the slowest sub-agent, at 38 seconds, while one implementer the driver started had run for 9m40s.

## Done when

Shown by tests on this branch:

- A run from 10:00 to 13:00 with two 30-minute parks reports a wall time of 2h.
- A gate round or function node that the driver runs with no session open counts in the wall time.
- Time paused, by a person or by a usage limit, does not count in the wall time.
- Time between a completed run and a later user-review fix round on the same branch does not count in the wall time.
- Agents running at the same time count once in the wall time.
- In a run with agents started by the driver and agents dispatched inside an engine session, the slowest sub-agent is the longest of them all, from either kind. The engine session itself is never named as a sub-agent.
- The JSON record, the Markdown report and the `/devscene:branch-status` digest agree on both figures, and the text that explains them describes the new meaning.

