# Run analytics — feat_setup_ledger

## Whole run

| Measure | Value |
|---|---|
| Sessions | 8 (0 incomplete) |
| Engine / planning node sessions | 2 / 6 |
| Span | 3h49m |
| Wall | 3h49m |
| Session wall, summed over sessions | 3h53m |
| Active | 3h24m |
| Host-suspended | 0.0s |
| Idle | 24m 55s |
| Cost | $65.80 |
| Input tokens (uncached) | 2050 |
| Total input tokens (incl. cache) | 147043841 |
| Output tokens | 587320 |
| Thinking tokens (main thread) | 117898 |
| Cache read tokens | 142959460 |
| Cache write tokens | 4082331 |
| Cache write tokens, main thread (5m / 1h) | 0 / 1680719 |
| Cache hit ratio | 0.9722 |
| Requests | 998 |
| Request latency p50 / p90 / p99 / max | 2.0s / 7.8s / 28.3s / 1m 07s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 29 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | devscene:layer-implementer — Fix Finding 2 (cli layer) — 17m 56s (session 8) |
| Rate-limit peak | seven_day 0.41 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 2 | 1-plan_writer | 10m 44s | 10m 44s | 0.0s | 10m 46s | $5.97 |
| 3 | 2-architecture_review | 2m 12s | 2m 12s | 0.0s | 2m 13s | $2.16 |
| 4 | 3-plan_review | 6m 57s | 6m 57s | 0.0s | 6m 58s | $5.59 |
| 5 | 4-plan_writer | 5m 04s | 5m 04s | 0.0s | 5m 06s | $2.08 |
| 6 | 5-architecture_review | 2m 42s | 2m 42s | 0.0s | 2m 43s | $2.30 |
| 7 | 6-plan_review | 4m 35s | 4m 35s | 0.0s | 4m 36s | $4.87 |

## Network refusals

8 of 8 sessions scanned.

No refused network call.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No possible network attempt in 2 round logs.

## Gate rounds

Wait is the orchestrator's wait on `run-test-suite.sh --wait <label>`, summed over every polling row whose command ends in that label; — when none matches, as for a label waited on fewer than three times in a session (no polling row is written for it) or a command cut at 160 characters.

A phase's test-file total sums each file's own seconds, so it exceeds the gate's wall time when files run in parallel.

### Round task_round_1 — fail

| Measure | Value |
|---|---|
| Wait (every run of task_round_1) | 55m 09s |
| Gate rows | 32 (complete) |
| Test files — full | 232 files, 27481.6 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| full | 1 | ok | 1 s |
| full | 2a | ok | 3 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 0 s |
| full | 2d | ok | 0 s |
| full | 2e | ok | 1 s |
| full | 3a | ok | 0 s |
| full | 3b | ok | 3 s |
| full | 3g | ok | 0 s |
| full | 3h | ok | 2 s |
| full | 4 | ok | 3378 s |
| full | 6a | FAIL | 3 s |
| full | 6b | ok | 1 s |
| full | 6c | ok | 1 s |
| full | 6d | ok | 4 s |
| full | 6e | ok | 0 s |
| full | 6f | ok | 0 s |
| full | 11 | ok | 26 s |
| full | 13a | ok | 0 s |
| full | 13b | ok | 1 s |
| full | 13c | ok | 16 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 1 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 9 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 1 s |
| full | 13j | ok | 56 s |
| full | 14a | ok | 8 s |
| full | 14c | ok | 8 s |
| full | 14d | SKIPPED | 0 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 232)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 1069.9 | 21 | 0 |
| test/remote-run.test.mjs | pass | 964.9 | 130 | 0 |
| test/doctor.test.mjs | pass | 860.8 | 1 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 853.6 | 27 | 0 |
| test/watcher-remote-job.test.mjs | pass | 833.1 | 29 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 830.5 | 17 | 0 |
| test/remote-control.test.mjs | pass | 826.9 | 83 | 0 |
| test/remote-control-review.test.mjs | pass | 782.1 | 33 | 0 |
| test/clone-trust-check.test.mjs | pass | 745.3 | 24 | 0 |
| test/watcher-run-profile.test.mjs | pass | 673.5 | 21 | 0 |

### Round task_round_2 — pass

| Measure | Value |
|---|---|
| Wait (every run of task_round_2) | 51m 35s |
| Gate rows | 32 (complete) |
| Test files — full | 232 files, 24856.9 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| focused | 6a | ok | 2 s |
| full | 1 | ok | 1 s |
| full | 2a | ok | 3 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 0 s |
| full | 2d | ok | 0 s |
| full | 2e | ok | 0 s |
| full | 3a | ok | 1 s |
| full | 3b | ok | 3 s |
| full | 3g | ok | 0 s |
| full | 3h | ok | 3 s |
| full | 4 | ok | 3077 s |
| full | 6b | ok | 1 s |
| full | 6c | ok | 1 s |
| full | 6d | ok | 3 s |
| full | 6e | ok | 0 s |
| full | 6f | ok | 0 s |
| full | 11 | ok | 22 s |
| full | 13a | ok | 1 s |
| full | 13b | ok | 0 s |
| full | 13c | ok | 17 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 1 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 9 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 1 s |
| full | 13j | ok | 58 s |
| full | 14a | ok | 6 s |
| full | 14c | ok | 7 s |
| full | 14d | SKIPPED | 0 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 232)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 1075.8 | 21 | 0 |
| test/remote-run.test.mjs | pass | 991.4 | 130 | 0 |
| test/doctor.test.mjs | pass | 915.8 | 1 | 0 |
| test/remote-control.test.mjs | pass | 872.7 | 83 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 858.6 | 27 | 0 |
| test/watcher-remote-job.test.mjs | pass | 848.7 | 29 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 820.6 | 17 | 0 |
| test/remote-control-review.test.mjs | pass | 807.9 | 33 | 0 |
| test/watcher-run-profile.test.mjs | pass | 666.2 | 21 | 0 |
| test/watcher-stall-reset-payloads.test.mjs | pass | 626.9 | 18 | 0 |

## Session 1 — 2026-12-04T12:01:54.656Z → 2026-12-04T12:02:47.779Z

Session id: `01f681bb-9d88-4a92-87a6-080a2d4e66e0`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 53.1s | 54.7s | 46.2s | 0.0s | 0.0s | 53.1s | 4.4s | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 17 | 1.2s | 2.1s | 4.0s | 4.0s | 0 |
| devscene:prompt-injection-reviewer | 1 | 1.3s | 1.3s | 1.3s | 1.3s | 0 |
| orchestrator | 16 | 1.2s | 2.1s | 4.0s | 4.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 1 | 4.4s | 4.4s |
| Bash | orchestrator | 13 | 8.7s | 5.7s |
| Read | devscene:prompt-injection-reviewer | 2 | 0.0s | 0.0s |
| Read | orchestrator | 2 | 0.3s | 0.2s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | orchestrator | 2 | 0.1s | 0.1s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:02:37.892Z | 5.7s | 572 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:25.265Z | 0.3s | 1266 | false | false |
| Bash | orchestrator | 2026-12-04T12:01:58.016Z | 0.3s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:02.330Z | 0.3s | 2492 | false | false |
| Read | orchestrator | 2026-12-04T12:02:27.075Z | 0.2s | 27357 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:19.704Z | 0.2s | 144 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:07.215Z | 0.2s | 106 | true | false |
| Bash | orchestrator | 2026-12-04T12:02:05.695Z | 0.2s | 145 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:29.082Z | 0.2s | 119 | false | false |
| Bash | orchestrator | 2026-12-04T12:02:22.811Z | 0.2s | 11473 | false | false |

#### Polling loops

None.

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:prompt-injection-reviewer | Screen task prompt | 4.4s | 1 | 358 | 4 | 31083 | 11104 | 19975 | 0.0832 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.88 |
| Cost — claude-opus-5-5 | $0.88 |
| Input tokens (uncached) | 38 |
| Total input tokens (incl. cache) | 977300 |
| Output tokens | 4872 |
| Thinking tokens (main thread) | 234 |
| Cache read tokens | 893828 |
| Cache write tokens | 83434 |
| Cache write tokens, main thread (5m / 1h) | 0 / 63459 |
| Cache hit ratio | 0.9146 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 34 | 946217 | 662 | 882724 | 63459 |
| sub-agents | 4 | 31083 | 358 | 11104 | 19975 |
| remainder | 0 | 0 | 3852 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 1 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 21 |
| Time to first token | 1.6s |
| Rate-limit peak | seven_day 0.36 |

## Session 2 — 2026-12-04T12:03:00.204Z → 2026-12-04T12:13:45.164Z

Session id: `7581c356-d45d-43ff-8984-e147587022c7`

Planning node: `1-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 10m 44s | 10m 46s | 10m 35s | 0.0s | 0.0s | 10m 44s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 51 | 1.7s | 22.3s | 1m 02s | 1m 02s | 0 |
| orchestrator | 51 | 1.7s | 22.3s | 1m 02s | 1m 02s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 31 | 9.8s | 0.5s |
| Edit | orchestrator | 3 | 0.2s | 0.1s |
| Read | orchestrator | 31 | 1.7s | 0.2s |
| Write | orchestrator | 10 | 0.9s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:07:43.652Z | 0.5s | 10295 | false | false |
| Bash | orchestrator | 2026-12-04T12:07:56.862Z | 0.4s | 1229 | false | false |
| Bash | orchestrator | 2026-12-04T12:03:00.511Z | 0.4s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:05:16.722Z | 0.3s | 709 | false | false |
| Bash | orchestrator | 2026-12-04T12:07:01.162Z | 0.3s | 1370 | false | false |
| Bash | orchestrator | 2026-12-04T12:06:36.909Z | 0.3s | 3239 | false | false |
| Bash | orchestrator | 2026-12-04T12:07:39.823Z | 0.3s | 698 | false | false |
| Bash | orchestrator | 2026-12-04T12:07:10.724Z | 0.3s | 2871 | false | false |
| Bash | orchestrator | 2026-12-04T12:05:36.483Z | 0.3s | 2601 | false | false |
| Bash | orchestrator | 2026-12-04T12:05:25.610Z | 0.3s | 5153 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.97 |
| Cost — claude-opus-5-5 | $5.97 |
| Input tokens (uncached) | 102 |
| Total input tokens (incl. cache) | 10512318 |
| Output tokens | 72311 |
| Thinking tokens (main thread) | 37516 |
| Cache read tokens | 10201639 |
| Cache write tokens | 310577 |
| Cache write tokens, main thread (5m / 1h) | 0 / 310577 |
| Cache hit ratio | 0.9704 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 102 | 10512318 | 703 | 10201639 | 310577 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 71608 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 76 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.36 |

## Session 3 — 2026-12-04T12:13:47.187Z → 2026-12-04T12:15:59.414Z

Session id: `48cb6271-3fb2-4018-9026-2f09ba1b991d`

Planning node: `2-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 12s | 2m 13s | 2m 09s | 0.0s | 0.0s | 2m 12s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 19 | 2.0s | 15.1s | 25.0s | 25.0s | 0 |
| orchestrator | 19 | 2.0s | 15.1s | 25.0s | 25.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 3.2s | 0.4s |
| Read | orchestrator | 25 | 1.5s | 0.3s |
| Write | orchestrator | 1 | 0.1s | 0.1s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:15:08.832Z | 0.4s | 472 | false | false |
| Bash | orchestrator | 2026-12-04T12:14:00.955Z | 0.4s | 519 | false | false |
| Bash | orchestrator | 2026-12-04T12:15:12.501Z | 0.3s | 238 | false | false |
| Read | orchestrator | 2026-12-04T12:13:53.542Z | 0.3s | 63749 | false | false |
| Bash | orchestrator | 2026-12-04T12:13:47.627Z | 0.3s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:14:40.381Z | 0.3s | 5501 | false | false |
| Bash | orchestrator | 2026-12-04T12:14:55.545Z | 0.2s | 6524 | false | false |
| Bash | orchestrator | 2026-12-04T12:13:50.589Z | 0.2s | 3574 | false | false |
| Bash | orchestrator | 2026-12-04T12:15:21.532Z | 0.2s | 637 | false | false |
| Bash | orchestrator | 2026-12-04T12:15:37.277Z | 0.2s | 31 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.16 |
| Cost — claude-opus-5-5 | $2.16 |
| Input tokens (uncached) | 38 |
| Total input tokens (incl. cache) | 2490063 |
| Output tokens | 14332 |
| Thinking tokens (main thread) | 7090 |
| Cache read tokens | 2314024 |
| Cache write tokens | 176001 |
| Cache write tokens, main thread (5m / 1h) | 0 / 176001 |
| Cache hit ratio | 0.9293 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 38 | 2490063 | 931 | 2314024 | 176001 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 13401 | 0 | 0 |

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
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.36 |

## Session 4 — 2026-12-04T12:13:47.149Z → 2026-12-04T12:20:44.584Z

Session id: `c1d9c99e-bfce-4fec-9807-0ffa46743118`

Planning node: `3-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 6m 57s | 6m 58s | 6m 47s | 0.0s | 0.0s | 6m 57s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 64 | 2.0s | 14.7s | 33.9s | 33.9s | 0 |
| orchestrator | 64 | 2.0s | 14.7s | 33.9s | 33.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 40 | 10.9s | 0.5s |
| Read | orchestrator | 45 | 2.0s | 0.3s |
| Write | orchestrator | 1 | 0.1s | 0.1s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:14:57.836Z | 0.5s | 2835 | false | false |
| Bash | orchestrator | 2026-12-04T12:16:41.498Z | 0.3s | 1459 | false | false |
| Bash | orchestrator | 2026-12-04T12:19:35.665Z | 0.3s | 699 | false | false |
| Bash | orchestrator | 2026-12-04T12:16:33.452Z | 0.3s | 1061 | false | false |
| Bash | orchestrator | 2026-12-04T12:17:42.017Z | 0.3s | 320 | false | false |
| Bash | orchestrator | 2026-12-04T12:13:47.427Z | 0.3s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:15:18.289Z | 0.3s | 5385 | false | false |
| Bash | orchestrator | 2026-12-04T12:17:06.386Z | 0.3s | 947 | false | false |
| Read | orchestrator | 2026-12-04T12:14:15.822Z | 0.3s | 63749 | false | false |
| Bash | orchestrator | 2026-12-04T12:16:13.116Z | 0.3s | 4102 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.59 |
| Cost — claude-opus-5-5 | $5.59 |
| Input tokens (uncached) | 128 |
| Total input tokens (incl. cache) | 12431204 |
| Output tokens | 43964 |
| Thinking tokens (main thread) | 27172 |
| Cache read tokens | 12146490 |
| Cache write tokens | 284586 |
| Cache write tokens, main thread (5m / 1h) | 0 / 284586 |
| Cache hit ratio | 0.9771 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 128 | 12431204 | 1390 | 12146490 | 284586 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 42574 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 87 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.37 |

## Session 5 — 2026-12-04T12:20:52.347Z → 2026-12-04T12:25:57.169Z

Session id: `f0d1cf0f-e8c9-4f74-b2ce-9f33bc92b7ba`

Planning node: `4-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 04s | 5m 06s | 5m 00s | 0.0s | 0.0s | 5m 04s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 32 | 2.4s | 11.6s | 1m 07s | 1m 07s | 0 |
| orchestrator | 32 | 2.4s | 11.6s | 1m 07s | 1m 07s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 23 | 6.4s | 0.4s |
| Edit | orchestrator | 13 | 0.6s | 0.1s |
| Read | orchestrator | 14 | 0.3s | 0.0s |
| Write | orchestrator | 2 | 0.1s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:20:52.805Z | 0.4s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:07.230Z | 0.4s | 3689 | false | false |
| Bash | orchestrator | 2026-12-04T12:21:07.831Z | 0.3s | 4220 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:54.255Z | 0.3s | 320 | false | false |
| Bash | orchestrator | 2026-12-04T12:22:31.093Z | 0.3s | 7562 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:14.431Z | 0.3s | 3553 | false | false |
| Bash | orchestrator | 2026-12-04T12:22:28.509Z | 0.3s | 6275 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:25.385Z | 0.2s | 8690 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:38.431Z | 0.2s | 2589 | false | false |
| Bash | orchestrator | 2026-12-04T12:23:59.615Z | 0.2s | 2328 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.08 |
| Cost — claude-opus-5-5 | $2.08 |
| Input tokens (uncached) | 64 |
| Total input tokens (incl. cache) | 2810975 |
| Output tokens | 34367 |
| Thinking tokens (main thread) | 18849 |
| Cache read tokens | 2704883 |
| Cache write tokens | 106028 |
| Cache write tokens, main thread (5m / 1h) | 0 / 106028 |
| Cache hit ratio | 0.9623 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 64 | 2810975 | 984 | 2704883 | 106028 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 33383 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 53 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.37 |

## Session 6 — 2026-12-04T12:25:59.244Z → 2026-12-04T12:28:41.361Z

Session id: `81b796a7-85e6-4422-a33e-ed0813bf46cb`

Planning node: `5-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 42s | 2m 43s | 2m 39s | 0.0s | 0.0s | 2m 42s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 23 | 1.9s | 10.6s | 35.5s | 35.5s | 0 |
| orchestrator | 23 | 1.9s | 10.6s | 35.5s | 35.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 13 | 3.4s | 0.4s |
| Read | orchestrator | 28 | 1.5s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:27:24.369Z | 0.4s | 182 | false | false |
| Bash | orchestrator | 2026-12-04T12:25:59.696Z | 0.3s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:28:10.072Z | 0.3s | 737 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:56.093Z | 0.3s | 582 | false | false |
| Read | orchestrator | 2026-12-04T12:26:18.464Z | 0.2s | 26273 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:35.480Z | 0.2s | 3056 | false | false |
| Read | orchestrator | 2026-12-04T12:26:19.017Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:17.926Z | 0.2s | 2355 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:08.664Z | 0.2s | 2471 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:39.303Z | 0.2s | 1456 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.30 |
| Cost — claude-opus-5-5 | $2.30 |
| Input tokens (uncached) | 46 |
| Total input tokens (incl. cache) | 3057452 |
| Output tokens | 18187 |
| Thinking tokens (main thread) | 8687 |
| Cache read tokens | 2887205 |
| Cache write tokens | 170201 |
| Cache write tokens, main thread (5m / 1h) | 0 / 170201 |
| Cache hit ratio | 0.9443 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 46 | 3057452 | 978 | 2887205 | 170201 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 17209 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 43 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.37 |

## Session 7 — 2026-12-04T12:25:59.211Z → 2026-12-04T12:30:34.671Z

Session id: `13c16cae-e7ce-4342-bd5b-e1df9693285e`

Planning node: `6-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 4m 35s | 4m 36s | 4m 25s | 0.0s | 0.0s | 4m 35s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 61 | 1.9s | 8.3s | 17.5s | 17.5s | 0 |
| orchestrator | 61 | 1.9s | 8.3s | 17.5s | 17.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 37 | 10.2s | 0.5s |
| Read | orchestrator | 42 | 1.9s | 0.3s |
| Write | orchestrator | 1 | 0.1s | 0.1s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-04T12:29:48.935Z | 0.5s | 610 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:06.272Z | 0.4s | 12176 | false | false |
| Bash | orchestrator | 2026-12-04T12:25:59.538Z | 0.4s | 45 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:47.461Z | 0.4s | 281 | false | false |
| Bash | orchestrator | 2026-12-04T12:26:05.438Z | 0.3s | 1809 | false | false |
| Bash | orchestrator | 2026-12-04T12:26:51.846Z | 0.3s | 320 | false | false |
| Bash | orchestrator | 2026-12-04T12:27:12.711Z | 0.3s | 814 | false | false |
| Bash | orchestrator | 2026-12-04T12:29:40.429Z | 0.3s | 1016 | false | false |
| Bash | orchestrator | 2026-12-04T12:26:59.112Z | 0.3s | 2264 | false | false |
| Read | orchestrator | 2026-12-04T12:26:27.085Z | 0.3s | 63749 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.87 |
| Cost — claude-opus-5-5 | $4.87 |
| Input tokens (uncached) | 122 |
| Total input tokens (incl. cache) | 11675699 |
| Output tokens | 28444 |
| Thinking tokens (main thread) | 14832 |
| Cache read tokens | 11423797 |
| Cache write tokens | 251780 |
| Cache write tokens, main thread (5m / 1h) | 0 / 251780 |
| Cache hit ratio | 0.9784 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 122 | 11675699 | 1333 | 11423797 | 251780 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 27111 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 81 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.37 |

## Session 8 — 2026-12-04T12:30:55.691Z → 2026-12-04T15:51:45.486Z

Session id: `d2599019-ba8f-4e91-b077-df794eb48bbd`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3h20m | 3h20m | 54m 33s | 0.0s | 24m 55s | 2h55m | 1h18m | none |

### Idle gaps (over 120 s)

| Start | Length | Context | Class |
|---|---|---|---|
| 2026-12-04T13:23:29.818Z | 9m 59s | devscene:layer-implementer | tool_running |
| 2026-12-04T13:33:58.963Z | 5m 31s | devscene:layer-implementer | tool_running |
| 2026-12-04T13:41:17.775Z | 2m 28s | devscene:layer-implementer | tool_running |
| 2026-12-04T13:55:42.948Z | 6m 54s | orchestrator | tool_running |

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 731 | 2.0s | 6.3s | 20.4s | 37.0s | 0 |
| devscene:architecture-reviewer | 26 | 2.4s | 6.9s | 12.4s | 12.4s | 0 |
| devscene:branch-reviewer | 56 | 3.2s | 10.4s | 28.3s | 28.3s | 0 |
| devscene:layer-implementer | 319 | 2.4s | 6.0s | 22.9s | 37.0s | 0 |
| devscene:review-plan-reviewer | 40 | 3.1s | 9.3s | 18.1s | 18.1s | 0 |
| devscene:skeptic-reviewer | 38 | 3.0s | 14.0s | 23.5s | 23.5s | 0 |
| devscene:statistics-plan-writer | 4 | 2.1s | 15.8s | 15.8s | 15.8s | 0 |
| devscene:test-fix-plan-writer | 9 | 2.0s | 6.7s | 6.7s | 6.7s | 0 |
| orchestrator | 239 | 1.6s | 2.1s | 7.4s | 11.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 25 | 1h18m | 17m 56s |
| Bash | devscene:architecture-reviewer | 21 | 5.8s | 0.4s |
| Bash | devscene:branch-reviewer | 49 | 14.0s | 0.9s |
| Bash | devscene:layer-implementer | 224 | 36m 45s | 9m 59s |
| Bash | devscene:review-plan-reviewer | 36 | 9.1s | 0.7s |
| Bash | devscene:skeptic-reviewer | 31 | 14.9s | 1.8s |
| Bash | devscene:statistics-plan-writer | 6 | 1.2s | 0.2s |
| Bash | devscene:test-fix-plan-writer | 9 | 1.8s | 0.3s |
| Bash | orchestrator | 304 | 1h54m | 6m 54s |
| Edit | devscene:layer-implementer | 194 | 19.3s | 4.6s |
| Edit | orchestrator | 12 | 1.0s | 0.4s |
| Grep | orchestrator | 1 | 0.0s | 0.0s |
| Read | devscene:architecture-reviewer | 20 | 0.6s | 0.2s |
| Read | devscene:branch-reviewer | 19 | 0.7s | 0.2s |
| Read | devscene:layer-implementer | 116 | 14.1s | 3.3s |
| Read | devscene:review-plan-reviewer | 32 | 0.5s | 0.0s |
| Read | devscene:skeptic-reviewer | 10 | 0.3s | 0.1s |
| Read | devscene:statistics-plan-writer | 2 | 0.0s | 0.0s |
| Read | devscene:test-fix-plan-writer | 5 | 0.0s | 0.0s |
| Read | orchestrator | 14 | 2.2s | 0.3s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | devscene:branch-reviewer | 6 | 0.4s | 0.1s |
| Write | devscene:layer-implementer | 4 | 0.3s | 0.1s |
| Write | devscene:review-plan-reviewer | 1 | 0.0s | 0.0s |
| Write | devscene:skeptic-reviewer | 3 | 0.2s | 0.1s |
| Write | devscene:statistics-plan-writer | 1 | 0.1s | 0.1s |
| Write | devscene:test-fix-plan-writer | 2 | 0.1s | 0.0s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | devscene:layer-implementer | 2026-12-04T13:23:29.818Z | 9m 59s | 839 | false | false |
| Bash | orchestrator | 2026-12-04T13:55:42.948Z | 6m 54s | 19 | true | false |
| Bash | devscene:layer-implementer | 2026-12-04T13:33:58.963Z | 5m 31s | 154 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T13:41:17.775Z | 2m 28s | 839 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T13:43:50.045Z | 2m 14s | 14015 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T13:18:17.858Z | 1m 48s | 8194 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T12:56:28.250Z | 1m 45s | 8192 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T13:43:49.453Z | 1m 43s | 949 | false | false |
| Bash | devscene:layer-implementer | 2026-12-04T12:54:39.052Z | 1m 40s | 3381 | false | false |
| Bash | orchestrator | 2026-12-04T13:54:15.974Z | 1m 15s | 19 | true | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| devscene:layer-implementer | bash scripts/python-service.sh --package devscene-flow-host test tests/test_boundary.py | 4 | 10.4s |
| devscene:layer-implementer | bash scripts/python-service.sh --package devscene-flow-host test tests/test_layers.py | 4 | 18.8s |
| devscene:layer-implementer | bash scripts/typecheck.sh | 18 | 4m 56s |
| devscene:layer-implementer | git diff --name-only HEAD | 3 | 0.8s |
| devscene:layer-implementer | git ls-files --others --exclude-standard | 3 | 0.8s |
| devscene:layer-implementer | git rev-parse --show-toplevel | 15 | 7.2s |
| devscene:layer-implementer | npm test --workspace cli -- test/agent-return-schemas.test.mjs | 3 | 2m 58s |
| devscene:layer-implementer | npm test --workspace cli -- test/no-container-home-paths.test.mjs | 4 | 21.4s |
| devscene:layer-implementer | npm test --workspace cli -- test/watcher-main-anchor.test.mjs | 3 | 2m 18s |
| devscene:review-plan-reviewer | git rev-parse --show-toplevel | 3 | 0.6s |
| orchestrator | bash <main_repo>/scripts/commit-on-branch.sh --repo <repo_root> --push --unit review_item --plan harness-runs/code_reviews/feat_setup_ledger_code_review.md --id | 3 | 34.4s |
| orchestrator | bash scripts/run-test-suite.sh --wait task_round_1 | 48 | 55m 09s |
| orchestrator | bash scripts/run-test-suite.sh --wait task_round_2 | 50 | 51m 35s |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE 2>/dev/null; echo checked | 92 | 2m 09s |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE 2>/dev/null; ls -la harness-runs/test_run_logs/feat_setup_ledger/; date | 3 | 2.2s |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE <main_repo>/harness-runs/AUTONOMOUS_STOP 2>/dev/null; cat harness-runs/.dispatch_counter 2>/dev/null \|\| echo 0 | 17 | 22.7s |

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:layer-implementer | Implement Task 1 | 3m 10s | 23 | 19091 | 48 | 1687444 | 1600624 | 86772 | 0.0158 |
| devscene:layer-implementer | Implement Task 2 | 3m 07s | 27 | 19560 | 56 | 1836490 | 1764935 | 71499 | 0.0156 |
| devscene:layer-implementer | Implement Task 3 | 2m 56s | 29 | 18026 | 60 | 2224409 | 2143940 | 80409 | 0.0146 |
| devscene:layer-implementer | Implement Task 4 | 1m 14s | 10 | 5924 | 22 | 653809 | 592499 | 61288 | 0.0062 |
| devscene:layer-implementer | Implement Task 5 | 5m 55s | 51 | 37424 | 104 | 5760628 | 5617365 | 143159 | 0.0295 |
| devscene:layer-implementer | Implement Task 6 | 2m 43s | 26 | 17140 | 54 | 1744519 | 1666757 | 77708 | 0.0135 |
| devscene:layer-implementer | Implement Task 7 | 6m 53s | 25 | 22284 | 52 | 1928006 | 1826906 | 101048 | 0.0344 |
| devscene:layer-implementer | Implement Task 8 | 1m 50s | 26 | 10168 | 54 | 1635554 | 1569930 | 65570 | 0.0092 |
| devscene:layer-implementer | Implement Task 9 | 4m 02s | 45 | 26423 | 92 | 6971307 | 6784073 | 187142 | 0.0201 |
| devscene:architecture-reviewer | Architecture review of branch | 1m 32s | 19 | 9542 | 40 | 2238699 | 2078026 | 160633 | 0.0077 |
| devscene:branch-reviewer | End-of-branch code review | 5m 05s | 48 | 32691 | 98 | 9165613 | 8919422 | 246093 | 0.0254 |
| devscene:review-plan-reviewer | Meta-review the code review | 1m 41s | 16 | 10723 | 34 | 1545774 | 1418228 | 127512 | 0.0084 |
| devscene:branch-reviewer | Adjust code review per meta | 56.0s | 8 | 6618 | 18 | 382300 | 341405 | 40877 | 0.0047 |
| devscene:review-plan-reviewer | Re-meta-review code review | 1m 24s | 11 | 9016 | 24 | 1149895 | 1005628 | 144243 | 0.007 |
| devscene:layer-implementer | Fix code-review Finding 3 | 2m 21s | 9 | 2722 | 20 | 566828 | 500800 | 66008 | 0.0118 |
| devscene:layer-implementer | Fix code-review Finding 1 | 41.6s | 10 | 2748 | 22 | 392220 | 366732 | 25466 | 0.0035 |
| devscene:layer-implementer | Fix Finding 2 (cli layer) | 17m 56s | 9 | 3106 | 20 | 361452 | 259560 | 101872 | 0.0894 |
| devscene:layer-implementer | Fix Finding 2 (general layer) | 5m 59s | 11 | 3101 | 24 | 594720 | 543581 | 51115 | 0.0298 |
| devscene:skeptic-reviewer | Adversarial skeptic review | 4m 37s | 38 | 28143 | 78 | 5614105 | 5406998 | 207029 | 0.023 |
| devscene:review-plan-reviewer | Meta-review skeptic review | 1m 13s | 13 | 7559 | 28 | 663735 | 599735 | 63972 | 0.0061 |
| devscene:layer-implementer | Fix skeptic Finding 1 | 36.2s | 8 | 3338 | 18 | 373761 | 326753 | 46990 | 0.003 |
| devscene:test-fix-plan-writer | Write test fix plan round 1 | 51.8s | 9 | 5702 | 20 | 484675 | 427260 | 57395 | 0.0043 |
| devscene:architecture-reviewer | Arch gate on test fix plan | 35.0s | 7 | 3713 | 16 | 430700 | 347555 | 83129 | 0.0029 |
| devscene:layer-implementer | Fix test-fix Finding 1 | 51.3s | 10 | 4309 | 22 | 540061 | 484176 | 55863 | 0.0043 |
| devscene:statistics-plan-writer | Write branch statistics | 30.0s | 4 | 3902 | 10 | 134551 | 105696 | 28845 | 0.0025 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $41.95 |
| Cost — claude-opus-5-5 | $41.95 |
| Input tokens (uncached) | 1512 |
| Total input tokens (incl. cache) | 103088830 |
| Output tokens | 370843 |
| Thinking tokens (main thread) | 3518 |
| Cache read tokens | 100387594 |
| Cache write tokens | 2699724 |
| Cache write tokens, main thread (5m / 1h) | 0 / 318087 |
| Cache hit ratio | 0.9738 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 478 | 54007575 | 5994 | 53689010 | 318087 |
| sub-agents | 1034 | 49081255 | 312973 | 46698584 | 2381637 |
| remainder | 0 | 0 | 51876 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 22 |
| Sub-agents spawned / failed / killed | 25 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 359 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.41 |
