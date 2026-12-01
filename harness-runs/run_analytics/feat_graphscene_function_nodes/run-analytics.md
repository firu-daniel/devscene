# Run analytics — feat_graphscene_function_nodes

## Whole run

| Measure | Value |
|---|---|
| Sessions | 2 (0 incomplete) |
| Engine / planning node sessions | 1 / 1 |
| Span | 8m 09s |
| Wall | 8m 06s |
| Session wall, summed over sessions | 8m 06s |
| Active | 8m 06s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| Cost | $5.70 |
| Input tokens (uncached) | 116 |
| Total input tokens (incl. cache) | 8731635 |
| Output tokens | 49172 |
| Thinking tokens (main thread) | 34309 |
| Cache read tokens | 8342507 |
| Cache write tokens | 389012 |
| Cache write tokens, main thread (5m / 1h) | 0 / 367779 |
| Cache hit ratio | 0.9554 |
| Requests | 56 |
| Request latency p50 / p90 / p99 / max | 1.5s / 12.5s / 1m 27s / 1m 27s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | devscene:prompt-injection-reviewer — Screen task prompt — 5.1s (session 1) |
| Rate-limit peak | seven_day 0.03 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 2 | 1-plan_writer | 7m 10s | 7m 10s | 0.0s | 7m 11s | $4.73 |

## Network refusals

2 of 2 sessions scanned.

No refused network call.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No Run gates round log was scanned.

## Session 1 — 2026-12-01T15:15:31.126Z → 2026-12-01T15:16:27.525Z

Session id: `fa1b8ca5-5afd-48dd-8d9a-27890052b2be`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 56.3s | 57.9s | 50.1s | 0.0s | 0.0s | 56.3s | 5.1s | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 19 | 1.4s | 3.0s | 4.2s | 4.2s | 0 |
| devscene:prompt-injection-reviewer | 1 | 1.3s | 1.3s | 1.3s | 1.3s | 0 |
| orchestrator | 18 | 1.4s | 3.0s | 4.2s | 4.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 1 | 5.1s | 5.1s |
| Bash | orchestrator | 15 | 8.3s | 5.7s |
| Read | devscene:prompt-injection-reviewer | 2 | 0.0s | 0.0s |
| Read | orchestrator | 5 | 0.4s | 0.2s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-01T15:16:15.595Z | 5.7s | 603 | false | false |
| Bash | orchestrator | 2026-12-01T15:16:22.971Z | 0.2s | 31 | false | false |
| Bash | orchestrator | 2026-12-01T15:15:33.015Z | 0.2s | 58 | false | false |
| Read | orchestrator | 2026-12-01T15:16:05.768Z | 0.2s | 26508 | false | false |
| Bash | orchestrator | 2026-12-01T15:15:42.028Z | 0.2s | 158 | false | false |
| Bash | orchestrator | 2026-12-01T15:15:56.187Z | 0.2s | 157 | false | false |
| Bash | orchestrator | 2026-12-01T15:16:04.236Z | 0.1s | 1064 | false | false |
| Bash | orchestrator | 2026-12-01T15:15:58.787Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-01T15:16:00.716Z | 0.1s | 606 | false | false |
| Bash | orchestrator | 2026-12-01T15:15:34.776Z | 0.1s | 2046 | false | false |

#### Polling loops

None.

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:prompt-injection-reviewer | Screen task prompt | 5.1s | 1 | 464 | 4 | 32483 | 11246 | 21233 | 0.0918 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.97 |
| Cost — claude-opus-5-5 | $0.97 |
| Input tokens (uncached) | 42 |
| Total input tokens (incl. cache) | 1160255 |
| Output tokens | 5457 |
| Thinking tokens (main thread) | 354 |
| Cache read tokens | 1071263 |
| Cache write tokens | 88950 |
| Cache write tokens, main thread (5m / 1h) | 0 / 67717 |
| Cache hit ratio | 0.9233 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 38 | 1127772 | 646 | 1060017 | 67717 |
| sub-agents | 4 | 32483 | 464 | 11246 | 21233 |
| remainder | 0 | 0 | 4347 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 1 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 26 |
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.02 |

## Session 2 — 2026-12-01T15:16:29.697Z → 2026-12-01T15:23:40.196Z

Session id: `d9a7a0ef-bbd1-4d5b-802c-20d4a409157d`

Planning node: `1-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 7m 10s | 7m 11s | 7m 06s | 0.0s | 0.0s | 7m 10s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 37 | 1.8s | 36.5s | 1m 27s | 1m 27s | 0 |
| orchestrator | 37 | 1.8s | 36.5s | 1m 27s | 1m 27s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 20 | 5.0s | 0.8s |
| Read | orchestrator | 39 | 2.0s | 0.3s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-01T15:17:15.972Z | 0.8s | 24301 | false | false |
| Bash | orchestrator | 2026-12-01T15:21:52.390Z | 0.4s | 842 | false | false |
| Bash | orchestrator | 2026-12-01T15:16:30.093Z | 0.3s | 58 | false | false |
| Read | orchestrator | 2026-12-01T15:16:33.892Z | 0.3s | 63696 | false | false |
| Bash | orchestrator | 2026-12-01T15:20:18.654Z | 0.3s | 1765 | false | false |
| Bash | orchestrator | 2026-12-01T15:22:02.311Z | 0.2s | 5185 | false | false |
| Read | orchestrator | 2026-12-01T15:16:34.403Z | 0.2s | 37415 | false | false |
| Read | orchestrator | 2026-12-01T15:16:49.346Z | 0.2s | 33775 | false | false |
| Read | orchestrator | 2026-12-01T15:16:36.786Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-01T15:20:45.501Z | 0.2s | 6245 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.73 |
| Cost — claude-opus-5-5 | $4.73 |
| Input tokens (uncached) | 74 |
| Total input tokens (incl. cache) | 7571380 |
| Output tokens | 43715 |
| Thinking tokens (main thread) | 33955 |
| Cache read tokens | 7271244 |
| Cache write tokens | 300062 |
| Cache write tokens, main thread (5m / 1h) | 0 / 300062 |
| Cache hit ratio | 0.9604 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 74 | 7571380 | 461 | 7271244 | 300062 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 43254 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 60 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.03 |
