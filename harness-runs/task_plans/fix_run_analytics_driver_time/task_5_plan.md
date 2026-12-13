### Task 5 — Pick the slowest sub-agent from driver-started agents too

**Goal:** Name as the slowest sub-agent the longest agent the run used, whether the run driver started it as a session of its own or a session dispatched it, and never name the engine session.

**Depends on:** Task 4, which edits the same program, `lib/run-analytics-report.jq`, and passes `work_intervals` into `run_of`. This task changes only how `slowest_subagent` is chosen.

**What is already in the record.** Each session record carries `kind`: `planning_node` for a session the run driver started, implementers and reviewers included, and `engine`, or no `kind` on an older record, for the orchestrating session. A `planning_node` record carries `node` as `<seq>-<node>`, for example `18-implement`, and its length in `time.wall_ms`. Agents dispatched inside a session of either kind are in its `subagents[]`, each with `duration_ms`.

**What this task produces, for Tasks 6 and 7.** `.run.slowest_subagent` keeps its shape, `{type, description, duration_ms, session}` or `null`. For a driver-started agent, `type` is the record's `node`, `description` is `agent started by the run driver`, `duration_ms` is the session's `time.wall_ms`, and `session` is its 1-based position.

### Targets

- `cli/templates/scripts/lib/run-analytics-report.jq`
- `cli/test/run-analytics-slowest-subagent.test.mjs` (new)

**Work:**

- [ ] `run-analytics-report.jq` → `run_of`: build the candidates from each session in order: the session itself when `is_node` holds and its `time.wall_ms` is a number, then its `subagents[]` with a numeric `duration_ms`. Take the longest, the first in that order on a tie. An incomplete node session is a candidate, because the agent did run.
- [ ] `run-analytics-report.jq` header: state both sources, the values a driver-started agent carries, the tie rule, and that an engine session is never a candidate. The Markdown row `Slowest sub-agent` needs no new format, since it renders the same four fields.
- [ ] `run-analytics-slowest-subagent.test.mjs`: run the program directly with `jq`, as `run-analytics-report-rounds.test.mjs` does, its header opening with the rule it enforces.

**Verification:**

- `run-analytics-slowest-subagent.test.mjs` passes, checking the rolled-up field and the Markdown row in each case:
  - the reported run's shape: a driver-started `18-implement` of 580636 ms and an agent of 37800 ms dispatched in the engine session name `18-implement`, rendered as `18-implement — agent started by the run driver — 9m 40s` with its session number;
  - with the dispatched agent the longer one, that agent is named with its own type and description;
  - an engine session longer than every agent is not named, and neither is a session without a `kind`;
  - an agent dispatched inside a driver-started session is a candidate;
  - a run with an engine session and no agent at all gives `null`, rendered as `—`.
