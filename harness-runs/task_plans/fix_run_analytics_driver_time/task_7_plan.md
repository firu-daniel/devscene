### Task 7 — Describe the new figures in the watcher document

**Goal:** Bring `docs/watcher.md` → `### Run analytics` in line with how the wall time and the slowest sub-agent are now computed, and document the file they rest on.

**Depends on:** Tasks 1 to 5, which built what this task describes:

- the watcher appends a `start` and a `stop` line per launch to `<state_dir>/autonomous_logs/<branch>.work-intervals.jsonl` (`autonomous-watcher.sh` → `record_work_event`, called in `spawn_engine`'s launch subshell and, for a launch the watcher kills, in `check_stalled_runs` and `check_push_refusals`);
- `run-analytics.sh` keeps each finished interval in the record's `work_intervals` array (`lib/run-analytics.jq` → mode `work_intervals`), still at `schema: 4`; a launch lost to a crash ends at its last recorded session event;
- `.run.wall_ms` is the length of the union of those intervals and the sessions' spans, and `.run.no_session_ms` is the part of it with no session open (`lib/run-analytics-report.jq` → `RUN TIME`);
- `.run.slowest_subagent` is the longest of the agents dispatched inside a session and the agents the run driver started as sessions of their own; an engine session is never named.

### Targets

- `docs/watcher.md`

**Work:**

- [ ] **What it records.**: add `work_intervals` to the description of the document and of what a document without it means.
- [ ] **Node sessions, and the run's time.**: replace the statement that wall is the union of the sessions' intervals with the new definition. Say what counts (agent sessions, function nodes, gate rounds, the time between them) and what does not (parks, pauses by a person or a usage limit, the time between a completed run and a later fix round). Say that idle now reads as time with a session open and none active, that wall is active plus idle plus `no_session_ms`, and correct the sentence that says non-overlapping sessions roll up to exactly their sums: that holds only for a record without work intervals.
- [ ] Add a short paragraph on the intervals file: who writes it and when, that it is machine-local while the committed record keeps its intervals, and the two limits. A run recorded before the file existed has no figure for its time without a session, and a job killed with its runner loses the interval it was in, as it loses that session's record.
- [ ] Add one sentence on how the slowest sub-agent is picked, in the same section.
- [ ] **The watcher records and commits it, after every session.**: say that a launch that ran no session still adds its interval to an existing record, so it is committed too.

**Verification:**

- Read the section against the headers of `autonomous-watcher.sh`, `run-analytics.sh`, `lib/run-analytics.jq` and `lib/run-analytics-report.jq` under `cli/templates/scripts/`: each field, file, function and mode it names exists there under that name.
- `git grep -n "union of the sessions'" -- docs/watcher.md` finds no sentence that defines the run's wall time by sessions alone.
- The example from the task prompt agrees with the text: a run from 10:00 to 13:00 with two 30-minute parks has a wall time of 2h.
