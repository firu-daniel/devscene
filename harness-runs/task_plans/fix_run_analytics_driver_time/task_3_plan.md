### Task 3 — Copy the work intervals into the analytics record

**Goal:** Have `run-analytics.sh` read the watcher's work-interval file and keep each finished interval in `run-analytics.json`, so the committed record holds them after the machine-local file is gone.

**Depends on:** Tasks 1 and 2, whose watcher appends to `<branch>.work-intervals.jsonl`, beside `<branch>.stream.jsonl`, one line per event: `{"event":"start","at":"2026-12-13T08:27:55Z"}` or `{"event":"stop","at":"…"}`, UTC at whole seconds. A launch that ends or is killed by the watcher has both. A launch lost to a host crash has only its `start`. A second `stop` may follow a kill. A launch can finish without creating `<branch>.stream.jsonl`, because only a session writes it: a driver pass that dispatches no session, in a GitHub Actions job whose `autonomous_logs/` starts empty, leaves the intervals file alone. That file is discarded with the runner, so this call is the only chance to record it.

**What this task produces, for Task 4.** A top-level `work_intervals` array in the document: `[{"start_at": "<ISO UTC>", "end_at": "<ISO UTC>"}, …]`, in file order, both values verbatim from the file except where the crash rule below supplies `end_at`. Every document written carries the array, possibly empty. `schema` stays `4`. A document may hold intervals and an empty `sessions` array, when no session has been recorded yet. **This task computes no run time**: `.run` and the Markdown are Task 4's, and `lib/run-analytics-report.jq` is not changed here.

### Targets

- `cli/templates/scripts/lib/run-analytics.jq`
- `cli/templates/scripts/run-analytics.sh`
- `cli/test/run-analytics-work-intervals.test.mjs` (new)
- `cli/test/watcher-run-analytics.test.mjs`

**Work:**

- [ ] `run-analytics.jq`: add mode `work_intervals`, reading raw lines with `inputs | fromjson?` and taking every variable the other modes take. `$known` comes through `--slurpfile` and holds `{"work_intervals": [...], "sessions": [{"first_at", "last_at"}, …]}`. The output is the array of NEW intervals, in file order. The rules:
  - a line that is not an object with `event` `start` or `stop` and an `at` that `ts_ms` parses is skipped;
  - a `stop` closes the open `start`; a `stop` with none open is ignored; an `at` earlier than its `start` gives a zero-length interval;
  - a `start` while another is open means the earlier launch was lost without a stop. It ends at the latest `last_at` among the sessions whose `first_at` is at or after its `start` and before the new `start`, and is left out when there is none;
  - a `start` still open at the end of the file is left for a later call;
  - an interval whose `start_at` is already recorded is emitted nowhere.
- [ ] `run-analytics.sh`: derive the file as `${stream%.stream.jsonl}.work-intervals.jsonl`, only when the stream's name ends `.stream.jsonl`, and read it only when it is a regular, non-symlink file. Derive it before the guard that exits 1 with `'<stream>' is not a readable file`, and relax that guard for one case: when nothing exists at the stream path (a dangling symlink counts as something) and the intervals file is such a file, read the stream as empty and create nothing at its path. A stream path that exists and is not a readable regular file, and a missing stream with no such intervals file, still exit 1. Run the mode after the new session records are final, passing the recorded and the new sessions. A failure on this path is one stderr line, `run-analytics: work intervals not read: <reason>`, and the sessions are still written, as for gate rounds.
- [ ] `run-analytics.sh`: accept a recorded document whose `work_intervals` is absent or is an array of objects with string `start_at` and `end_at`; anything else is refused by the existing message. Append the new intervals in the merge and never rewrite a recorded one. The `no session in <stream_file>` exit also requires that the call has no new interval: with one and no recorded document, write a record holding the interval and no session, since in a job no later call will see the file.
- [ ] Both headers: state the file, the mode's call, input, rules and output, the new document key, and the neutral-variable list including the new mode. In the exit map, `recorded 0 session(s)` also covers a call that added only intervals, `no session in` also means no new interval, and exit 1 for a missing stream applies only when there is no intervals file to read. Extend the unknown-mode error's list of modes.
- [ ] Tests: new `run-analytics-work-intervals.test.mjs`, modelled on `run-analytics-node-overlap.test.mjs`. Update `watcher-run-analytics.test.mjs`: its case "a resume that adds no session adds no analytics commit and pushes nothing" no longer holds, because every launch now adds an interval. Make it assert that such a resume adds one interval and no session, commits the record and pushes once. Adjust the push counts in the case after it, and the header's description.

**Verification:**

- `run-analytics-work-intervals.test.mjs` passes:
  - `start`, `stop`, `start`, `stop` gives two intervals with the file's own values, and `schema` is 4;
  - a second call over the same files changes no byte; a later pair is appended and the earlier ones are unchanged;
  - a call that adds an interval and no session prints `recorded 0 session(s) for <branch>` and records it;
  - an open last `start` is not recorded, and is recorded once its `stop` arrives;
  - `start`, `start`, `stop` with a session inside the first launch ends the first interval at that session's `last_at`; with no session there it is left out;
  - a repeated `stop`, a non-JSON line and an unknown event are ignored;
  - beside a stream that holds a session, no intervals file, and a symlink in its place, both give an empty array and exit 0;
  - with no stream file and a `start`/`stop` pair, the call exits 0, prints `recorded 0 session(s) for <branch>`, records the interval and creates no stream file: once beside a recorded document, whose sessions stay unchanged, and once with no document, where `sessions` is `[]` and a later call with a session extends the record;
  - with no document, an empty stream and a `start`/`stop` pair also records the interval; with only an open `start` it prints `no session in <stream_file>` and writes nothing;
  - no stream and no intervals file exits 1, as today, and so do no stream with a symlink in the intervals file's place, and a directory at the stream path beside a valid intervals file;
  - with the file gone and a recorded document present, the recorded intervals survive, as in a later job on a fresh runner;
  - a document without the key is read and extended, and one whose `work_intervals` is not such an array is refused and left byte-identical.
- `watcher-run-analytics.test.mjs` passes, and still shows that a failing or missing `run-analytics.sh` changes neither status nor notifications.
- Neither program uses a construct the header's jq 1.5 floor rules out.
