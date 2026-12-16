# Run analytics — feat_run_reports_row_commit

## Whole run

| Measure | Value |
|---|---|
| Sessions | 22 (0 incomplete) |
| Engine / planning node sessions | 1 / 21 |
| Span | 1h49m |
| Wall | 1h49m |
| Session wall, summed over sessions | 49m 35s |
| Active | 46m 56s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| No session open | 1h03m |
| Cost | $34.16 |
| Input tokens (uncached) | 870 |
| Total input tokens (incl. cache) | 45883770 |
| Output tokens | 276856 |
| Thinking tokens (main thread) | 114460 |
| Cache read tokens | 43389919 |
| Cache write tokens | 2492981 |
| Cache write tokens, main thread (5m / 1h) | 0 / 2492981 |
| Cache hit ratio | 0.9456 |
| Requests | 435 |
| Request latency p50 / p90 / p99 / max | 1.8s / 9.1s / 33.3s / 1m 07s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 22 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | 2-plan_writer — agent started by the run driver — 7m 11s (session 2) |
| Rate-limit peak | seven_day 0.15 |

Wall runs from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round. Span runs from the first session's start to the last session's end, stopped time included, so Wall can exceed it. Overlapping time counts once. Wall is Active plus Idle plus No session open, the last being the driver's own work, such as gate rounds and function nodes. A session recorded without a work interval counts by its own span. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 0.6s | 0.6s | 0.0s | 2.1s | $0.10 |
| 2 | 2-plan_writer | 7m 11s | 7m 11s | 0.0s | 7m 12s | $4.14 |
| 3 | 3-architecture_review | 1m 20s | 1m 20s | 0.0s | 1m 21s | $2.06 |
| 4 | 4-plan_review | 5m 51s | 5m 51s | 0.0s | 5m 52s | $4.29 |
| 5 | 5-plan_writer | 3m 17s | 3m 17s | 0.0s | 3m 18s | $1.41 |
| 6 | 6-architecture_review | 1m 18s | 1m 18s | 0.0s | 1m 20s | $1.36 |
| 7 | 7-plan_review | 3m 59s | 3m 59s | 0.0s | 4m 00s | $3.76 |
| 8 | 8-implement | 43.1s | 43.1s | 0.0s | 44.5s | $0.40 |
| 9 | 9-implement | 1m 04s | 1m 04s | 0.0s | 1m 06s | $0.63 |
| 10 | 10-implement | 2m 59s | 2m 59s | 0.0s | 3m 01s | $1.22 |
| 11 | 11-implement | 3m 04s | 3m 04s | 0.0s | 3m 06s | $1.52 |
| 12 | 12-implement | 5m 59s | 5m 59s | 0.0s | 6m 00s | $1.27 |
| 13 | 13-implement | 36.9s | 36.9s | 0.0s | 38.4s | $0.52 |
| 14 | 14-generate | 50.4s | 50.4s | 0.0s | 51.6s | $1.65 |
| 15 | 15-generate | 3m 03s | 3m 03s | 0.0s | 3m 04s | $2.78 |
| 16 | 16-meta | 1m 14s | 1m 14s | 0.0s | 1m 15s | $1.53 |
| 17 | 17-implement | 1m 01s | 1m 01s | 0.0s | 1m 03s | $0.40 |
| 18 | 18-generate | 2m 44s | 2m 44s | 0.0s | 2m 45s | $2.10 |
| 19 | 19-meta | 1m 05s | 1m 05s | 0.0s | 1m 06s | $1.36 |
| 20 | 20-implement | 38.5s | 38.5s | 0.0s | 39.8s | $0.33 |
| 21 | 21-write | 31.7s | 31.7s | 0.0s | 33.2s | $0.35 |

## Network refusals

22 of 22 sessions scanned.

No refused network call.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No possible network attempt in 1 round logs.

## Gate rounds

Wait is the orchestrator's wait on `run-test-suite.sh --wait <label>`, summed over every polling row whose command ends in that label; — when none matches, as for a label waited on fewer than three times in a session (no polling row is written for it) or a command cut at 160 characters.

A phase's test-file total sums each file's own seconds, so it exceeds the gate's wall time when files run in parallel.

### Round task_round_1 — pass

| Measure | Value |
|---|---|
| Wait (every run of task_round_1) | — |
| Gate rows | 35 (complete) |
| Test files — full | 251 files, 23672.6 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| full | 1 | ok | 1 s |
| full | 2a | ok | 1 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 0 s |
| full | 2d | ok | 0 s |
| full | 2e | ok | 1 s |
| full | 3a | ok | 0 s |
| full | 3b | ok | 1 s |
| full | 3g | ok | 1 s |
| full | 3h | ok | 1 s |
| full | 4 | ok | 2899 s |
| full | 6a | ok | 3 s |
| full | 6b | ok | 0 s |
| full | 6c | ok | 1 s |
| full | 6d | ok | 5 s |
| full | 6e | ok | 0 s |
| full | 6f | ok | 1 s |
| full | 11 | ok | 14 s |
| full | 13a | ok | 1 s |
| full | 13b | ok | 0 s |
| full | 13c | ok | 18 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 0 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 8 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 1 s |
| full | 13j | ok | 526 s |
| full | 13k | ok | 1 s |
| full | 13l | ok | 0 s |
| full | 13m | ok | 38 s |
| full | 14a | ok | 8 s |
| full | 14c | ok | 7 s |
| full | 14d | SKIPPED | 1 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 251)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 928.7 | 21 | 0 |
| test/remote-run.test.mjs | pass | 908.5 | 132 | 0 |
| test/doctor.test.mjs | pass | 891.5 | 1 | 0 |
| test/remote-control.test.mjs | pass | 780.8 | 83 | 0 |
| test/watcher-remote-job.test.mjs | pass | 775.2 | 29 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 768.7 | 27 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 737.4 | 17 | 0 |
| test/remote-control-review.test.mjs | pass | 686.9 | 33 | 0 |
| test/watcher-run-profile.test.mjs | pass | 608.3 | 21 | 0 |
| test/flow-walker.test.mjs | pass | 576.8 | 16 | 0 |

## Session 1 — 2026-12-16T11:38:48.062Z → 2026-12-16T11:38:48.746Z

Session id: `d2edfac1-ad2b-44f3-bf0d-f6ca9349a40a`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 0.6s | 2.1s | 2.1s | 0.0s | 0.0s | 0.6s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 0.6s | 0.6s | 0.6s | 0.6s | 0 |
| orchestrator | 2 | 0.6s | 0.6s | 0.6s | 0.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-16T11:38:48.062Z | 0.0s | 1283 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.10 |
| Cost — claude-opus-5-5 | $0.10 |
| Input tokens (uncached) | 4 |
| Total input tokens (incl. cache) | 24402 |
| Output tokens | 127 |
| Thinking tokens (main thread) | 0 |
| Cache read tokens | 11931 |
| Cache write tokens | 12467 |
| Cache write tokens, main thread (5m / 1h) | 0 / 12467 |
| Cache hit ratio | 0.4889 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 24402 | 36 | 11931 | 12467 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 91 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 2 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.12 |

## Session 2 — 2026-12-16T11:38:59.203Z → 2026-12-16T11:46:10.295Z

Session id: `eded77d2-5dee-4b6f-b71a-15177980194a`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 7m 11s | 7m 12s | 7m 05s | 0.0s | 0.0s | 7m 11s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 40 | 2.5s | 27.0s | 48.4s | 48.4s | 0 |
| orchestrator | 40 | 2.5s | 27.0s | 48.4s | 48.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 23 | 6.6s | 0.7s |
| Edit | orchestrator | 5 | 0.2s | 0.0s |
| Read | orchestrator | 28 | 0.2s | 0.0s |
| Write | orchestrator | 6 | 0.1s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:39:48.589Z | 0.7s | 18042 | false | false |
| Bash | orchestrator | 2026-12-16T11:39:10.947Z | 0.5s | 3060 | false | false |
| Bash | orchestrator | 2026-12-16T11:40:20.755Z | 0.5s | 7431 | false | false |
| Bash | orchestrator | 2026-12-16T11:40:48.945Z | 0.3s | 3465 | false | false |
| Bash | orchestrator | 2026-12-16T11:39:23.695Z | 0.3s | 4742 | false | false |
| Bash | orchestrator | 2026-12-16T11:40:26.432Z | 0.3s | 27 | false | false |
| Bash | orchestrator | 2026-12-16T11:40:00.032Z | 0.3s | 7976 | false | false |
| Bash | orchestrator | 2026-12-16T11:38:59.546Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:42:07.038Z | 0.2s | 902 | false | false |
| Bash | orchestrator | 2026-12-16T11:41:59.137Z | 0.2s | 7432 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.14 |
| Cost — claude-opus-5-5 | $4.14 |
| Input tokens (uncached) | 80 |
| Total input tokens (incl. cache) | 6091835 |
| Output tokens | 46842 |
| Thinking tokens (main thread) | 26425 |
| Cache read tokens | 5836799 |
| Cache write tokens | 254956 |
| Cache write tokens, main thread (5m / 1h) | 0 / 254956 |
| Cache hit ratio | 0.9581 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 80 | 6091835 | 410 | 5836799 | 254956 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 46432 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 63 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.13 |

## Session 3 — 2026-12-16T11:46:11.956Z → 2026-12-16T11:47:32.331Z

Session id: `606a849a-6c1a-410b-baa1-9589b09c8f59`

Planning node: `3-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 20s | 1m 21s | 1m 19s | 0.0s | 0.0s | 1m 20s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 16 | 1.6s | 10.1s | 12.0s | 12.0s | 0 |
| orchestrator | 16 | 1.6s | 10.1s | 12.0s | 12.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 8 | 2.1s | 0.7s |
| Read | orchestrator | 25 | 0.4s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:46:44.520Z | 0.7s | 139 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:59.049Z | 0.2s | 5613 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:12.488Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:47:13.227Z | 0.2s | 414 | false | false |
| Read | orchestrator | 2026-12-16T11:46:45.074Z | 0.2s | 6690 | false | false |
| Bash | orchestrator | 2026-12-16T11:47:20.012Z | 0.1s | 1342 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:13.688Z | 0.1s | 7779 | false | false |
| Bash | orchestrator | 2026-12-16T11:47:23.821Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:17.288Z | 0.0s | 727 | true | true |
| Write | orchestrator | 2026-12-16T11:47:25.636Z | 0.0s | 227 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.06 |
| Cost — claude-opus-5-5 | $2.06 |
| Input tokens (uncached) | 32 |
| Total input tokens (incl. cache) | 2024514 |
| Output tokens | 8590 |
| Thinking tokens (main thread) | 4065 |
| Cache read tokens | 1833747 |
| Cache write tokens | 190735 |
| Cache write tokens, main thread (5m / 1h) | 0 / 190735 |
| Cache hit ratio | 0.9058 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 32 | 2024514 | 151 | 1833747 | 190735 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 8439 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 35 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.13 |

## Session 4 — 2026-12-16T11:46:12.115Z → 2026-12-16T11:52:03.662Z

Session id: `718b01d1-9448-4624-bb6c-8b257a2f8320`

Planning node: `4-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 51s | 5m 52s | 5m 46s | 0.0s | 0.0s | 5m 51s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 49 | 2.1s | 15.7s | 1m 07s | 1m 07s | 0 |
| orchestrator | 49 | 2.1s | 15.7s | 1m 07s | 1m 07s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 30 | 6.3s | 0.4s |
| Read | orchestrator | 35 | 0.3s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:49:33.216Z | 0.4s | 157 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:12.501Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:47:32.332Z | 0.2s | 1131 | false | false |
| Bash | orchestrator | 2026-12-16T11:47:02.923Z | 0.2s | 975 | false | false |
| Bash | orchestrator | 2026-12-16T11:48:17.276Z | 0.2s | 4289 | false | false |
| Bash | orchestrator | 2026-12-16T11:49:41.677Z | 0.2s | 14356 | false | false |
| Bash | orchestrator | 2026-12-16T11:49:01.322Z | 0.2s | 2320 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:32.717Z | 0.2s | 3 | false | false |
| Bash | orchestrator | 2026-12-16T11:46:17.240Z | 0.2s | 6324 | false | false |
| Bash | orchestrator | 2026-12-16T11:48:21.938Z | 0.2s | 3536 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.29 |
| Cost — claude-opus-5-5 | $4.29 |
| Input tokens (uncached) | 98 |
| Total input tokens (incl. cache) | 7809745 |
| Output tokens | 37843 |
| Thinking tokens (main thread) | 24140 |
| Cache read tokens | 7557107 |
| Cache write tokens | 252540 |
| Cache write tokens, main thread (5m / 1h) | 0 / 252540 |
| Cache hit ratio | 0.9677 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 98 | 7809745 | 1180 | 7557107 | 252540 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 36663 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 67 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.13 |

## Session 5 — 2026-12-16T11:52:11.445Z → 2026-12-16T11:55:29.248Z

Session id: `51a0b543-1fee-4527-8115-a20cb1927d65`

Planning node: `5-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 17s | 3m 18s | 3m 15s | 0.0s | 0.0s | 3m 17s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 31 | 2.1s | 7.3s | 9.6s | 9.6s | 0 |
| orchestrator | 31 | 2.1s | 7.3s | 9.6s | 9.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 15 | 2.8s | 0.3s |
| Edit | orchestrator | 6 | 0.1s | 0.0s |
| Read | orchestrator | 13 | 0.0s | 0.0s |
| Write | orchestrator | 5 | 0.1s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:52:11.819Z | 0.3s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:52:32.000Z | 0.2s | 1544 | false | false |
| Bash | orchestrator | 2026-12-16T11:53:46.983Z | 0.2s | 3120 | false | false |
| Bash | orchestrator | 2026-12-16T11:52:35.706Z | 0.2s | 5160 | false | false |
| Bash | orchestrator | 2026-12-16T11:53:51.678Z | 0.2s | 1808 | false | false |
| Bash | orchestrator | 2026-12-16T11:52:39.419Z | 0.1s | 9158 | false | false |
| Bash | orchestrator | 2026-12-16T11:54:05.868Z | 0.1s | 1529 | false | false |
| Bash | orchestrator | 2026-12-16T11:53:40.642Z | 0.1s | 682 | false | false |
| Bash | orchestrator | 2026-12-16T11:53:02.703Z | 0.1s | 570 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:11.749Z | 0.1s | 3 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.41 |
| Cost — claude-opus-5-5 | $1.41 |
| Input tokens (uncached) | 62 |
| Total input tokens (incl. cache) | 1935859 |
| Output tokens | 23253 |
| Thinking tokens (main thread) | 6915 |
| Cache read tokens | 1863957 |
| Cache write tokens | 71840 |
| Cache write tokens, main thread (5m / 1h) | 0 / 71840 |
| Cache hit ratio | 0.9629 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 62 | 1935859 | 282 | 1863957 | 71840 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 22971 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 40 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.13 |

## Session 6 — 2026-12-16T11:55:31.452Z → 2026-12-16T11:56:50.400Z

Session id: `26ea9738-e39f-46a4-a897-2ca255ec1c1b`

Planning node: `6-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 18s | 1m 20s | 1m 19s | 0.0s | 0.0s | 1m 18s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 2.5s | 7.1s | 19.2s | 19.2s | 0 |
| orchestrator | 14 | 2.5s | 7.1s | 19.2s | 19.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 6 | 1.0s | 0.2s |
| Read | orchestrator | 25 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:55:31.924Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:59.585Z | 0.2s | 7244 | false | false |
| Bash | orchestrator | 2026-12-16T11:56:24.403Z | 0.1s | 2625 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:34.964Z | 0.1s | 1162 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:52.900Z | 0.1s | 1537 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:39.936Z | 0.0s | 727 | true | true |
| Read | orchestrator | 2026-12-16T11:55:32.325Z | 0.0s | 8331 | false | false |
| Read | orchestrator | 2026-12-16T11:56:03.786Z | 0.0s | 6690 | false | false |
| Write | orchestrator | 2026-12-16T11:56:44.317Z | 0.0s | 227 | false | false |
| Read | orchestrator | 2026-12-16T11:56:29.673Z | 0.0s | 7018 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.36 |
| Cost — claude-opus-5-5 | $1.36 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 1161648 |
| Output tokens | 8853 |
| Thinking tokens (main thread) | 3625 |
| Cache read tokens | 1039897 |
| Cache write tokens | 121723 |
| Cache write tokens, main thread (5m / 1h) | 0 / 121723 |
| Cache hit ratio | 0.8952 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 1161648 | 807 | 1039897 | 121723 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 8046 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 33 |
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.13 |

## Session 7 — 2026-12-16T11:55:31.101Z → 2026-12-16T11:59:30.685Z

Session id: `6e134f47-b94c-4386-a3c4-f90de1c7624e`

Planning node: `7-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 59s | 4m 00s | 3m 56s | 0.0s | 0.0s | 3m 59s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 38 | 2.0s | 9.6s | 39.3s | 39.3s | 0 |
| orchestrator | 38 | 2.0s | 9.6s | 39.3s | 39.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 27 | 4.6s | 0.2s |
| Read | orchestrator | 37 | 0.3s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T11:55:31.496Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:56:27.634Z | 0.2s | 1100 | false | false |
| Bash | orchestrator | 2026-12-16T11:57:42.963Z | 0.2s | 1456 | false | false |
| Bash | orchestrator | 2026-12-16T11:56:33.088Z | 0.1s | 795 | false | false |
| Bash | orchestrator | 2026-12-16T11:57:59.934Z | 0.1s | 929 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:33.917Z | 0.1s | 9690 | false | false |
| Bash | orchestrator | 2026-12-16T11:58:25.257Z | 0.1s | 865 | false | false |
| Bash | orchestrator | 2026-12-16T11:57:54.964Z | 0.1s | 2201 | false | false |
| Bash | orchestrator | 2026-12-16T11:57:04.245Z | 0.1s | 1812 | false | false |
| Bash | orchestrator | 2026-12-16T11:55:55.356Z | 0.1s | 3 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $3.76 |
| Cost — claude-opus-5-5 | $3.76 |
| Input tokens (uncached) | 76 |
| Total input tokens (incl. cache) | 6846524 |
| Output tokens | 26228 |
| Thinking tokens (main thread) | 14777 |
| Cache read tokens | 6606663 |
| Cache write tokens | 239785 |
| Cache write tokens, main thread (5m / 1h) | 0 / 239785 |
| Cache hit ratio | 0.965 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 76 | 6846524 | 1031 | 6606663 | 239785 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 25197 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 66 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.14 |

## Session 8 — 2026-12-16T11:59:52.219Z → 2026-12-16T12:00:35.343Z

Session id: `4148f5e3-56b2-4de9-9a87-9820464dd933`

Planning node: `8-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 43.1s | 44.5s | 27.9s | 0.0s | 0.0s | 43.1s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 10 | 1.4s | 5.9s | 5.9s | 5.9s | 0 |
| orchestrator | 10 | 1.4s | 5.9s | 5.9s | 5.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 8 | 16.6s | 15.4s |
| Edit | orchestrator | 2 | 0.0s | 0.0s |
| Read | orchestrator | 3 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:00:09.636Z | 15.4s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T11:59:52.219Z | 0.3s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T11:59:55.662Z | 0.2s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T11:59:57.509Z | 0.1s | 619 | false | false |
| Bash | orchestrator | 2026-12-16T12:00:05.118Z | 0.1s | 727 | true | true |
| Bash | orchestrator | 2026-12-16T12:00:07.349Z | 0.1s | 899 | false | false |
| Bash | orchestrator | 2026-12-16T12:00:07.851Z | 0.1s | 48 | false | false |
| Bash | orchestrator | 2026-12-16T12:00:06.797Z | 0.0s | 727 | true | true |
| Edit | orchestrator | 2026-12-16T12:00:29.320Z | 0.0s | 230 | false | false |
| Edit | orchestrator | 2026-12-16T12:00:03.815Z | 0.0s | 137 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.40 |
| Cost — claude-opus-5-5 | $0.40 |
| Input tokens (uncached) | 20 |
| Total input tokens (incl. cache) | 339313 |
| Output tokens | 2896 |
| Thinking tokens (main thread) | 256 |
| Cache read tokens | 304217 |
| Cache write tokens | 35076 |
| Cache write tokens, main thread (5m / 1h) | 0 / 35076 |
| Cache hit ratio | 0.8966 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 20 | 339313 | 812 | 304217 | 35076 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 2084 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 14 |
| Time to first token | 1.3s |
| Rate-limit peak | seven_day 0.14 |

## Session 9 — 2026-12-16T12:00:42.888Z → 2026-12-16T12:01:47.750Z

Session id: `99752a61-6da3-4d90-a610-2c203e474005`

Planning node: `9-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 04s | 1m 06s | 53.2s | 0.0s | 0.0s | 1m 04s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 13 | 1.3s | 7.8s | 8.0s | 8.0s | 0 |
| orchestrator | 13 | 1.3s | 7.8s | 8.0s | 8.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 14.0s | 6.1s |
| Edit | orchestrator | 5 | 0.1s | 0.0s |
| Read | orchestrator | 4 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:01:27.391Z | 6.1s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:18.553Z | 3.3s | 434 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:37.857Z | 1.8s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:00:42.888Z | 0.7s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:37.156Z | 0.7s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:23.762Z | 0.2s | 7062 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:25.447Z | 0.2s | 106 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:25.945Z | 0.2s | 136 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:26.636Z | 0.1s | 5551 | false | false |
| Bash | orchestrator | 2026-12-16T12:01:08.445Z | 0.1s | 727 | true | true |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.63 |
| Cost — claude-opus-5-5 | $0.63 |
| Input tokens (uncached) | 26 |
| Total input tokens (incl. cache) | 650257 |
| Output tokens | 6568 |
| Thinking tokens (main thread) | 446 |
| Cache read tokens | 603036 |
| Cache write tokens | 47195 |
| Cache write tokens, main thread (5m / 1h) | 0 / 47195 |
| Cache hit ratio | 0.9274 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 26 | 650257 | 1055 | 603036 | 47195 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5513 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 21 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.14 |

## Session 10 — 2026-12-16T12:01:56.165Z → 2026-12-16T12:04:56.109Z

Session id: `9bd87306-f303-4918-b920-2ac0be1bee46`

Planning node: `10-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 59s | 3m 01s | 1m 41s | 0.0s | 0.0s | 2m 59s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 29 | 1.3s | 2.3s | 8.2s | 8.2s | 0 |
| orchestrator | 29 | 1.3s | 2.3s | 8.2s | 8.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 27 | 1m 36s | 26.3s |
| Edit | orchestrator | 7 | 0.2s | 0.0s |
| Read | orchestrator | 7 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:03:19.589Z | 26.3s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:03:03.320Z | 14.9s | 434 | false | false |
| Bash | orchestrator | 2026-12-16T12:04:12.220Z | 10.8s | 1844 | true | false |
| Bash | orchestrator | 2026-12-16T12:03:49.542Z | 9.9s | 69 | false | false |
| Bash | orchestrator | 2026-12-16T12:03:49.190Z | 9.9s | 1539 | true | false |
| Bash | orchestrator | 2026-12-16T12:04:35.672Z | 8.7s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:04:27.077Z | 5.5s | 1456 | true | false |
| Bash | orchestrator | 2026-12-16T12:04:11.770Z | 4.0s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:04:11.169Z | 1.3s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:02:00.424Z | 0.4s | 1181 | false | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| orchestrator | bash scripts/typecheck.sh | 4 | 35.1s |

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.22 |
| Cost — claude-opus-5-5 | $1.22 |
| Input tokens (uncached) | 58 |
| Total input tokens (incl. cache) | 1968146 |
| Output tokens | 11633 |
| Thinking tokens (main thread) | 1054 |
| Cache read tokens | 1892551 |
| Cache write tokens | 75537 |
| Cache write tokens, main thread (5m / 1h) | 0 / 75537 |
| Cache hit ratio | 0.9616 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 58 | 1968146 | 416 | 1892551 | 75537 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 11217 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 42 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.14 |

## Session 11 — 2026-12-16T12:05:04.713Z → 2026-12-16T12:08:09.589Z

Session id: `798fd5e2-9377-4a4c-b7b7-df53226da8ff`

Planning node: `11-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 04s | 3m 06s | 1m 47s | 0.0s | 0.0s | 3m 04s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 26 | 1.4s | 5.3s | 8.8s | 8.8s | 0 |
| orchestrator | 26 | 1.4s | 5.3s | 8.8s | 8.8s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 14 | 1m 18s | 20.8s |
| Edit | orchestrator | 13 | 0.3s | 0.0s |
| Read | orchestrator | 9 | 0.3s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:05:59.869Z | 20.8s | 514 | false | false |
| Bash | orchestrator | 2026-12-16T12:07:44.313Z | 16.7s | 514 | false | false |
| Bash | orchestrator | 2026-12-16T12:06:56.242Z | 14.2s | 514 | false | false |
| Bash | orchestrator | 2026-12-16T12:07:11.841Z | 7.6s | 2068 | true | false |
| Bash | orchestrator | 2026-12-16T12:07:25.219Z | 7.0s | 1461 | true | false |
| Bash | orchestrator | 2026-12-16T12:07:37.348Z | 5.4s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:06:27.768Z | 5.2s | 1868 | true | false |
| Bash | orchestrator | 2026-12-16T12:05:04.713Z | 0.3s | 55 | false | false |
| Read | orchestrator | 2026-12-16T12:05:14.225Z | 0.2s | 93923 | false | false |
| Bash | orchestrator | 2026-12-16T12:06:22.826Z | 0.2s | 2492 | false | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| orchestrator | bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py | 3 | 51.9s |
| orchestrator | bash scripts/typecheck.sh | 4 | 25.4s |

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.52 |
| Cost — claude-opus-5-5 | $1.52 |
| Input tokens (uncached) | 52 |
| Total input tokens (incl. cache) | 2400629 |
| Output tokens | 12805 |
| Thinking tokens (main thread) | 2003 |
| Cache read tokens | 2300067 |
| Cache write tokens | 100510 |
| Cache write tokens, main thread (5m / 1h) | 0 / 100510 |
| Cache hit ratio | 0.9581 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 52 | 2400629 | 283 | 2300067 | 100510 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 12522 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 37 |
| Time to first token | 1.7s |
| Rate-limit peak | seven_day 0.14 |

## Session 12 — 2026-12-16T12:08:17.407Z → 2026-12-16T12:14:16.616Z

Session id: `a8ea6e5e-fb3a-4f2d-a950-d8960d582b91`

Planning node: `12-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 59s | 6m 00s | 2m 22s | 0.0s | 0.0s | 5m 59s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 26 | 2.0s | 7.3s | 7.7s | 7.7s | 0 |
| orchestrator | 26 | 2.0s | 7.3s | 7.7s | 7.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 20 | 4m 17s | 1m 30s |
| Edit | orchestrator | 12 | 0.3s | 0.0s |
| Read | orchestrator | 6 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:11:01.695Z | 1m 30s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:13:20.368Z | 43.9s | 541 | false | false |
| Bash | orchestrator | 2026-12-16T12:13:19.686Z | 39.0s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:10:00.582Z | 26.1s | 2890 | true | false |
| Bash | orchestrator | 2026-12-16T12:09:20.401Z | 24.4s | 2419 | true | false |
| Bash | orchestrator | 2026-12-16T12:10:32.886Z | 11.9s | 4237 | true | false |
| Bash | orchestrator | 2026-12-16T12:12:56.059Z | 9.8s | 1421 | true | false |
| Bash | orchestrator | 2026-12-16T12:13:08.918Z | 8.5s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:12:34.968Z | 0.5s | 3068 | false | false |
| Bash | orchestrator | 2026-12-16T12:09:48.593Z | 0.2s | 1151 | false | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| orchestrator | bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_row_commit.py | 4 | 3m 00s |

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.27 |
| Cost — claude-opus-5-5 | $1.27 |
| Input tokens (uncached) | 52 |
| Total input tokens (incl. cache) | 1776959 |
| Output tokens | 16725 |
| Thinking tokens (main thread) | 3642 |
| Cache read tokens | 1702618 |
| Cache write tokens | 74289 |
| Cache write tokens, main thread (5m / 1h) | 0 / 74289 |
| Cache hit ratio | 0.9582 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 52 | 1776959 | 342 | 1702618 | 74289 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 16383 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 40 |
| Time to first token | 1.3s |
| Rate-limit peak | seven_day 0.14 |

## Session 13 — 2026-12-16T12:14:24.378Z → 2026-12-16T12:15:01.353Z

Session id: `f20db25c-c85b-40b4-a029-bd504812bd30`

Planning node: `13-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 36.9s | 38.4s | 28.2s | 0.0s | 0.0s | 36.9s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 10 | 1.4s | 5.6s | 5.6s | 5.6s | 0 |
| orchestrator | 10 | 1.4s | 5.6s | 5.6s | 5.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 8 | 10.5s | 8.8s |
| Edit | orchestrator | 2 | 0.0s | 0.0s |
| Read | orchestrator | 4 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:14:42.032Z | 8.8s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:29.138Z | 0.4s | 803 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:31.280Z | 0.3s | 868 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:24.378Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:39.712Z | 0.2s | 843 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:38.558Z | 0.2s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:14:36.948Z | 0.1s | 727 | true | true |
| Bash | orchestrator | 2026-12-16T12:14:39.158Z | 0.0s | 727 | true | true |
| Edit | orchestrator | 2026-12-16T12:14:55.675Z | 0.0s | 230 | false | false |
| Edit | orchestrator | 2026-12-16T12:14:34.410Z | 0.0s | 123 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.52 |
| Cost — claude-opus-5-5 | $0.52 |
| Input tokens (uncached) | 20 |
| Total input tokens (incl. cache) | 496680 |
| Output tokens | 3147 |
| Thinking tokens (main thread) | 235 |
| Cache read tokens | 451202 |
| Cache write tokens | 45458 |
| Cache write tokens, main thread (5m / 1h) | 0 / 45458 |
| Cache hit ratio | 0.9084 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 20 | 496680 | 835 | 451202 | 45458 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 2312 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 15 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.14 |

## Session 14 — 2026-12-16T12:15:22.659Z → 2026-12-16T12:16:13.145Z

Session id: `a0644b60-9538-4d0e-a4df-32790c426fd1`

Planning node: `14-generate`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 50.4s | 51.6s | 50.6s | 0.0s | 0.0s | 50.4s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 2.1s | 8.2s | 10.4s | 10.4s | 0 |
| orchestrator | 11 | 2.1s | 8.2s | 10.4s | 10.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 6 | 1.4s | 0.3s |
| Read | orchestrator | 15 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:15:23.167Z | 0.3s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:15:26.031Z | 0.2s | 1799 | false | false |
| Bash | orchestrator | 2026-12-16T12:15:59.043Z | 0.2s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:15:52.791Z | 0.2s | 1801 | false | false |
| Bash | orchestrator | 2026-12-16T12:15:40.067Z | 0.1s | 27455 | false | false |
| Bash | orchestrator | 2026-12-16T12:15:33.112Z | 0.1s | 298 | false | false |
| Write | orchestrator | 2026-12-16T12:16:07.561Z | 0.0s | 237 | false | false |
| Read | orchestrator | 2026-12-16T12:15:26.584Z | 0.0s | 4585 | false | false |
| Read | orchestrator | 2026-12-16T12:15:30.359Z | 0.0s | 10311 | false | false |
| Read | orchestrator | 2026-12-16T12:15:29.960Z | 0.0s | 65176 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.65 |
| Cost — claude-opus-5-5 | $1.65 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 1299347 |
| Output tokens | 5547 |
| Thinking tokens (main thread) | 1608 |
| Cache read tokens | 1135822 |
| Cache write tokens | 163503 |
| Cache write tokens, main thread (5m / 1h) | 0 / 163503 |
| Cache hit ratio | 0.8741 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 1299347 | 124 | 1135822 | 163503 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5423 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 23 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.14 |

## Session 15 — 2026-12-16T12:16:34.792Z → 2026-12-16T12:19:38.197Z

Session id: `744a4efc-450d-4507-a114-4fa4d863a7d7`

Planning node: `15-generate`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 03s | 3m 04s | 2m 57s | 0.0s | 0.0s | 3m 03s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 25 | 1.8s | 15.3s | 21.9s | 21.9s | 0 |
| orchestrator | 25 | 1.8s | 15.3s | 21.9s | 21.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 20 | 7.5s | 0.9s |
| Read | orchestrator | 18 | 0.3s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:17:08.863Z | 0.9s | 6 | false | false |
| Bash | orchestrator | 2026-12-16T12:17:06.411Z | 0.8s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:18:30.767Z | 0.8s | 3100 | false | false |
| Bash | orchestrator | 2026-12-16T12:18:26.150Z | 0.7s | 15443 | false | false |
| Bash | orchestrator | 2026-12-16T12:16:35.239Z | 0.4s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:16:38.257Z | 0.3s | 1925 | false | false |
| Bash | orchestrator | 2026-12-16T12:16:41.669Z | 0.3s | 613 | false | false |
| Bash | orchestrator | 2026-12-16T12:18:35.354Z | 0.3s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:18:37.373Z | 0.2s | 1508 | false | false |
| Bash | orchestrator | 2026-12-16T12:16:45.809Z | 0.2s | 840 | true | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.78 |
| Cost — claude-opus-5-5 | $2.78 |
| Input tokens (uncached) | 50 |
| Total input tokens (incl. cache) | 3729265 |
| Output tokens | 19547 |
| Thinking tokens (main thread) | 9767 |
| Cache read tokens | 3518950 |
| Cache write tokens | 210265 |
| Cache write tokens, main thread (5m / 1h) | 0 / 210265 |
| Cache hit ratio | 0.9436 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 50 | 3729265 | 969 | 3518950 | 210265 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 18578 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 41 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.14 |

## Session 16 — 2026-12-16T12:19:39.888Z → 2026-12-16T12:20:54.343Z

Session id: `fbd9e091-5157-44a5-be1f-81ae96594fbf`

Planning node: `16-meta`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 14s | 1m 15s | 1m 14s | 0.0s | 0.0s | 1m 14s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 15 | 1.6s | 10.9s | 15.9s | 15.9s | 0 |
| orchestrator | 15 | 1.6s | 10.9s | 15.9s | 15.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 12 | 2.3s | 0.3s |
| Read | orchestrator | 16 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:19:40.272Z | 0.3s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:19:40.971Z | 0.2s | 26898 | false | false |
| Bash | orchestrator | 2026-12-16T12:20:17.970Z | 0.2s | 13920 | false | false |
| Bash | orchestrator | 2026-12-16T12:19:46.676Z | 0.2s | 16196 | false | false |
| Bash | orchestrator | 2026-12-16T12:19:54.870Z | 0.1s | 543 | false | false |
| Bash | orchestrator | 2026-12-16T12:20:34.929Z | 0.1s | 81 | false | false |
| Bash | orchestrator | 2026-12-16T12:19:53.267Z | 0.1s | 166 | false | false |
| Bash | orchestrator | 2026-12-16T12:19:53.900Z | 0.1s | 331 | false | false |
| Bash | orchestrator | 2026-12-16T12:20:37.709Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:20:06.699Z | 0.1s | 4486 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.53 |
| Cost — claude-opus-5-5 | $1.53 |
| Input tokens (uncached) | 30 |
| Total input tokens (incl. cache) | 1366322 |
| Output tokens | 8190 |
| Thinking tokens (main thread) | 3092 |
| Cache read tokens | 1226348 |
| Cache write tokens | 139944 |
| Cache write tokens, main thread (5m / 1h) | 0 / 139944 |
| Cache hit ratio | 0.8976 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 30 | 1366322 | 124 | 1226348 | 139944 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 8066 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 30 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.14 |

## Session 17 — 2026-12-16T12:21:02.653Z → 2026-12-16T12:22:04.322Z

Session id: `884b9ea8-5984-4739-8bb2-a6572622beb4`

Planning node: `17-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 01s | 1m 03s | 24.8s | 0.0s | 0.0s | 1m 01s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 8 | 1.5s | 7.2s | 7.2s | 7.2s | 0 |
| orchestrator | 8 | 1.5s | 7.2s | 7.2s | 7.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 4 | 38.0s | 29.6s |
| Edit | orchestrator | 2 | 0.0s | 0.0s |
| Read | orchestrator | 4 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:21:18.117Z | 29.6s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:21:48.892Z | 8.1s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:21:02.653Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:21:16.225Z | 0.0s | 727 | true | true |
| Read | orchestrator | 2026-12-16T12:21:04.438Z | 0.0s | 4017 | false | false |
| Read | orchestrator | 2026-12-16T12:21:07.079Z | 0.0s | 7720 | false | false |
| Read | orchestrator | 2026-12-16T12:21:05.391Z | 0.0s | 8331 | false | false |
| Edit | orchestrator | 2026-12-16T12:21:12.437Z | 0.0s | 219 | false | false |
| Edit | orchestrator | 2026-12-16T12:21:13.988Z | 0.0s | 219 | false | false |
| Read | orchestrator | 2026-12-16T12:21:04.988Z | 0.0s | 32893 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.40 |
| Cost — claude-opus-5-5 | $0.40 |
| Input tokens (uncached) | 16 |
| Total input tokens (incl. cache) | 342045 |
| Output tokens | 2601 |
| Thinking tokens (main thread) | 194 |
| Cache read tokens | 306577 |
| Cache write tokens | 35452 |
| Cache write tokens, main thread (5m / 1h) | 0 / 35452 |
| Cache hit ratio | 0.8963 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 16 | 342045 | 130 | 306577 | 35452 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 2471 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 11 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.14 |

## Session 18 — 2026-12-16T12:22:25.882Z → 2026-12-16T12:25:10.032Z

Session id: `9694e68d-1cb1-4028-9f20-8d6cb0f05c9d`

Planning node: `18-generate`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 44s | 2m 45s | 2m 42s | 0.0s | 0.0s | 2m 44s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 25 | 1.9s | 10.5s | 29.1s | 29.1s | 0 |
| orchestrator | 25 | 1.9s | 10.5s | 29.1s | 29.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 18 | 3.7s | 0.3s |
| Read | orchestrator | 17 | 0.1s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:24:35.526Z | 0.3s | 3999 | false | false |
| Bash | orchestrator | 2026-12-16T12:23:54.694Z | 0.3s | 12553 | false | false |
| Bash | orchestrator | 2026-12-16T12:23:51.573Z | 0.2s | 339 | false | false |
| Bash | orchestrator | 2026-12-16T12:24:05.108Z | 0.2s | 200 | false | false |
| Bash | orchestrator | 2026-12-16T12:22:26.393Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:24:42.977Z | 0.2s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:23:49.133Z | 0.2s | 347 | false | false |
| Bash | orchestrator | 2026-12-16T12:23:28.933Z | 0.2s | 3440 | false | false |
| Bash | orchestrator | 2026-12-16T12:22:29.617Z | 0.2s | 2192 | false | false |
| Bash | orchestrator | 2026-12-16T12:22:50.970Z | 0.1s | 331 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.10 |
| Cost — claude-opus-5-5 | $2.10 |
| Input tokens (uncached) | 50 |
| Total input tokens (incl. cache) | 2621745 |
| Output tokens | 17539 |
| Thinking tokens (main thread) | 9204 |
| Cache read tokens | 2464926 |
| Cache write tokens | 156769 |
| Cache write tokens, main thread (5m / 1h) | 0 / 156769 |
| Cache hit ratio | 0.9402 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 50 | 2621745 | 274 | 2464926 | 156769 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 17265 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 38 |
| Time to first token | 1.3s |
| Rate-limit peak | seven_day 0.15 |

## Session 19 — 2026-12-16T12:25:11.797Z → 2026-12-16T12:26:16.961Z

Session id: `f6e29e24-f6dd-4dc3-8fa6-c509fb0e071c`

Planning node: `19-meta`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 05s | 1m 06s | 1m 04s | 0.0s | 0.0s | 1m 05s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 15 | 1.7s | 8.1s | 12.7s | 12.7s | 0 |
| orchestrator | 15 | 1.7s | 8.1s | 12.7s | 12.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 12 | 2.1s | 0.3s |
| Read | orchestrator | 15 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:25:12.289Z | 0.3s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:37.710Z | 0.2s | 2020 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:30.629Z | 0.1s | 543 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:15.004Z | 0.1s | 10682 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:56.607Z | 0.1s | 1543 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:40.364Z | 0.1s | 707 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:02.640Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:13.092Z | 0.1s | 18857 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:23.486Z | 0.1s | 440 | false | false |
| Bash | orchestrator | 2026-12-16T12:25:42.457Z | 0.1s | 2155 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.36 |
| Cost — claude-opus-5-5 | $1.36 |
| Input tokens (uncached) | 30 |
| Total input tokens (incl. cache) | 1354145 |
| Output tokens | 6981 |
| Thinking tokens (main thread) | 2228 |
| Cache read tokens | 1232457 |
| Cache write tokens | 121658 |
| Cache write tokens, main thread (5m / 1h) | 0 / 121658 |
| Cache hit ratio | 0.9101 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 30 | 1354145 | 122 | 1232457 | 121658 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 6859 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 29 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.15 |

## Session 20 — 2026-12-16T12:26:24.745Z → 2026-12-16T12:27:03.252Z

Session id: `c49f9586-4487-426c-b259-665af37234ef`

Planning node: `20-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 38.5s | 39.8s | 28.6s | 0.0s | 0.0s | 38.5s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 12 | 1.4s | 2.1s | 5.8s | 5.8s | 0 |
| orchestrator | 12 | 1.4s | 2.1s | 5.8s | 5.8s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 14 | 19.1s | 5.4s |
| Edit | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T12:26:40.211Z | 5.4s | 1040 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:40.712Z | 5.2s | 46 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:53.143Z | 4.2s | 541 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:52.593Z | 1.7s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:51.990Z | 0.7s | 433 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:24.745Z | 0.2s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:28.163Z | 0.2s | 3717 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:47.002Z | 0.2s | 64 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:30.470Z | 0.2s | 6369 | false | false |
| Bash | orchestrator | 2026-12-16T12:26:26.450Z | 0.1s | 2105 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.33 |
| Cost — claude-opus-5-5 | $0.33 |
| Input tokens (uncached) | 24 |
| Total input tokens (incl. cache) | 399248 |
| Output tokens | 2969 |
| Thinking tokens (main thread) | 352 |
| Cache read tokens | 374409 |
| Cache write tokens | 24815 |
| Cache write tokens, main thread (5m / 1h) | 0 / 24815 |
| Cache hit ratio | 0.9378 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 24 | 399248 | 149 | 374409 | 24815 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 2820 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 16 |
| Time to first token | 1.3s |
| Rate-limit peak | seven_day 0.15 |

## Session 21 — 2026-12-16T13:26:34.477Z → 2026-12-16T13:27:06.258Z

Session id: `a6a36851-b12b-4d40-b167-f296829635e1`

Planning node: `21-write`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 31.7s | 33.2s | 32.3s | 0.0s | 0.0s | 31.7s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 6 | 2.0s | 16.7s | 16.7s | 16.7s | 0 |
| orchestrator | 6 | 2.0s | 16.7s | 16.7s | 16.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 5 | 1.6s | 0.6s |
| Read | orchestrator | 2 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T13:26:34.477Z | 0.6s | 55 | false | false |
| Bash | orchestrator | 2026-12-16T13:26:38.040Z | 0.2s | 264 | false | false |
| Bash | orchestrator | 2026-12-16T13:26:45.093Z | 0.2s | 6 | false | false |
| Bash | orchestrator | 2026-12-16T13:26:40.796Z | 0.2s | 1745 | false | false |
| Bash | orchestrator | 2026-12-16T13:26:40.329Z | 0.2s | 1608 | false | false |
| Write | orchestrator | 2026-12-16T13:27:02.099Z | 0.0s | 226 | false | false |
| Read | orchestrator | 2026-12-16T13:26:34.857Z | 0.0s | 10442 | false | false |
| Read | orchestrator | 2026-12-16T13:26:35.257Z | 0.0s | 10311 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.35 |
| Cost — claude-opus-5-5 | $0.35 |
| Input tokens (uncached) | 12 |
| Total input tokens (incl. cache) | 168364 |
| Output tokens | 4290 |
| Thinking tokens (main thread) | 99 |
| Cache read tokens | 138815 |
| Cache write tokens | 29537 |
| Cache write tokens, main thread (5m / 1h) | 0 / 29537 |
| Cache hit ratio | 0.8245 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 12 | 168364 | 60 | 138815 | 29537 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 4230 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 9 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.15 |

## Session 22 — 2026-12-16T13:27:45.762Z → 2026-12-16T13:28:42.287Z

Session id: `f0156588-9962-4b16-b013-a776fa15f470`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 56.5s | 57.9s | 36.3s | 0.0s | 0.0s | 56.5s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 1.6s | 2.4s | 6.1s | 6.1s | 0 |
| orchestrator | 14 | 1.6s | 2.4s | 6.1s | 6.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 10 | 21.5s | 7.2s |
| Edit | orchestrator | 1 | 0.0s | 0.0s |
| Read | orchestrator | 3 | 0.0s | 0.0s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-16T13:28:09.029Z | 7.2s | 616 | false | false |
| Bash | orchestrator | 2026-12-16T13:28:18.235Z | 6.5s | 158 | true | false |
| Bash | orchestrator | 2026-12-16T13:28:27.993Z | 6.1s | 616 | false | false |
| Bash | orchestrator | 2026-12-16T13:28:26.052Z | 0.4s | 1767 | false | false |
| Bash | orchestrator | 2026-12-16T13:27:49.030Z | 0.3s | 2075 | false | false |
| Bash | orchestrator | 2026-12-16T13:28:05.414Z | 0.2s | 119 | false | false |
| Bash | orchestrator | 2026-12-16T13:27:51.076Z | 0.1s | 2647 | true | false |
| Bash | orchestrator | 2026-12-16T13:28:01.932Z | 0.1s | 1065 | false | false |
| Bash | orchestrator | 2026-12-16T13:27:56.635Z | 0.1s | 8938 | false | false |
| Bash | orchestrator | 2026-12-16T13:27:54.091Z | 0.0s | 727 | true | true |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.98 |
| Cost — claude-opus-5-5 | $0.98 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 1076778 |
| Output tokens | 3682 |
| Thinking tokens (main thread) | 333 |
| Cache read tokens | 987823 |
| Cache write tokens | 88927 |
| Cache write tokens, main thread (5m / 1h) | 0 / 88927 |
| Cache hit ratio | 0.9174 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 1076778 | 259 | 987823 | 88927 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 3423 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 17 |
| Time to first token | 1.4s |
| Rate-limit peak | seven_day 0.15 |
