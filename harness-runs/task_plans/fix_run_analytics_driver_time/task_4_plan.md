### Task 4 — Compute wall time from the work intervals

**Goal:** Make the run's wall time the time from its start to its completion minus the time it was stopped, in the JSON record and the Markdown report, and describe that meaning wherever the report explains the figure.

**Depends on:** Task 3, which writes a top-level `work_intervals` array into `run-analytics.json`: `[{"start_at": "<ISO UTC>", "end_at": "<ISO UTC>"}, …]`, one per launch of the run. Time the run was parked, paused by a person or a usage limit, or completed and waiting for a review round lies between intervals. The array is absent from a document written before it existed. A document may hold intervals and an empty `sessions` array: Task 3 writes one when a launch ended before any session was recorded. `schema` stays `4`.

**What this task produces, for Tasks 6 and 7.**

- `.run.wall_ms`: the run's working time, as defined below.
- `.run.no_session_ms` (new): the part of it in which no session was open, which covers function nodes, gate rounds and the steps between sessions. It is `0` without work intervals, and `null` when `wall_ms` is `null`.
- `.run.active_ms`, `idle_ms` and `host_suspended_ms` keep today's values and cover time with a session open. `wall_ms = active_ms + idle_ms + no_session_ms`.

`slowest_subagent` is Task 5's.

### Targets

- `cli/templates/scripts/lib/run-analytics-report.jq`
- `cli/templates/state-dir/run_analytics/README.md`
- `cli/test/run-analytics-report-work-time.test.mjs` (new)

**Work:**

- [ ] `run-analytics-report.jq`, the roll-up: give `run_time` and `run_of` the document's `work_intervals` (absent reads as `[]`). With S the timed sessions' spans and W the parsed intervals with `end_at` at or after `start_at`, `no_session_ms` is the length of the union of S and W minus the length of the union of S, through the existing `merge_iv` / `iv_len`. `wall_ms` is today's figure plus `no_session_ms`. When today's figure is `null` and W is not empty, it counts as 0: with no session, `wall_ms` and `no_session_ms` are both the length of the union of W, while `active_ms` and `idle_ms` stay `null`. When today's figure is `null` and W is empty, `wall_ms` and `no_session_ms` are `null`. Computing it this way leaves a document without intervals exactly as it is today, and counts a session that lies outside every interval by its own span. The `rollup` and `markdown` modes must use the same function, since `markdown` recomputes `.run`.
- [ ] `run-analytics-report.jq`, `check_doc`: a `work_intervals` that is present and not an array is an error naming it.
- [ ] `run-analytics-report.jq`, `whole_run`: add a `No session open` row after `Idle`. Replace the sentence that begins `Wall, Active, Host-suspended and Idle are the run's own` with text saying that Wall runs from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round; that overlapping time counts once; that Wall is Active plus Idle plus No session open, the last being the driver's own work such as gate rounds and function nodes; and that a session recorded without a work interval counts by its own span. Keep the sentence on the summed session wall.
- [ ] `run-analytics-report.jq` header: add the key to *Document* and `no_session_ms` to the roll-up's field list, and rewrite `RUN TIME` to the method above. State two limits: a host suspend with no session open is in the wall time but not in `host_suspended_ms`, and a run recorded before work intervals existed has no figure for its time without a session.
- [ ] `cli/templates/state-dir/run_analytics/README.md`: describe `work_intervals`, the new meaning of Wall and the No session open figure in the paragraph that explains the whole-run figures, and add to the paragraph on misreadings that No session open is not idle time.

**Verification:**

- `run-analytics-report-work-time.test.mjs` passes, running the program directly with `jq` as `run-analytics-report-rounds.test.mjs` does, every expected value worked out by hand in its header:
  - intervals 10:00–10:45, 11:15–12:00 and 12:30–13:00, a run with two 30-minute parks, give `wall_ms` 7200000 and the Markdown row `| Wall | 2h00m |`;
  - an interval holding two sessions and a 48-minute gate round between them, with no session open, counts the round in `wall_ms` and in `no_session_ms`, and not in `idle_ms`;
  - time between two intervals counts nowhere, in one case shaped as a pause and in one as a completed run followed hours later by a fix round;
  - two sessions over the same 20 minutes inside one interval count once;
  - `wall_ms` equals `active_ms + idle_ms + no_session_ms` in every case above;
  - a document without `work_intervals` gives the same `wall_ms` as the sum or union of its sessions and `no_session_ms` 0, and a session outside every interval adds its own span;
  - the Markdown's Wall and No session open rows show the rolled-up values, and its explanation names parked and paused time;
  - a document with one 48-minute interval and an empty `sessions` array gives `wall_ms` and `no_session_ms` 2880000 and `active_ms` and `idle_ms` `null`, and its Markdown renders; with neither sessions nor intervals, `wall_ms` and `no_session_ms` are `null`;
  - a `work_intervals` that is not an array is refused.
- Reading the README and the header beside the program, no sentence still says that the wall time is the union of the sessions alone.
