# Run analytics — fix_review_questions_park

## Whole run

| Measure | Value |
|---|---|
| Sessions | 2 (0 incomplete) |
| Engine / planning node sessions | 0 / 2 |
| Span | 7m 09s |
| Wall | 7m 00s |
| Session wall, summed over sessions | 7m 00s |
| Active | 7m 00s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| Cost | $5.15 |
| Input tokens (uncached) | 102 |
| Total input tokens (incl. cache) | 9687507 |
| Output tokens | 43877 |
| Thinking tokens (main thread) | 32638 |
| Cache read tokens | 9387879 |
| Cache write tokens | 299526 |
| Cache write tokens, main thread (5m / 1h) | 0 / 299526 |
| Cache hit ratio | 0.9691 |
| Requests | 51 |
| Request latency p50 / p90 / p99 / max | 1.9s / 25.3s / 39.6s / 39.6s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | — |
| Rate-limit peak | seven_day 0.6 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 0.6s | 0.6s | 0.0s | 1.8s | $0.12 |
| 2 | 2-plan_writer | 6m 59s | 6m 59s | 0.0s | 7m 00s | $5.04 |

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

## Session 1 — 2026-12-08T07:28:32.530Z → 2026-12-08T07:28:33.145Z

Session id: `6b4e68ad-257e-4a20-8c7b-a8e1e8d5a0ba`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 0.6s | 1.8s | 1.7s | 0.0s | 0.0s | 0.6s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 0.5s | 0.5s | 0.5s | 0.5s | 0 |
| orchestrator | 2 | 0.5s | 0.5s | 0.5s | 0.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T07:28:32.530Z | 0.0s | 6317 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.12 |
| Cost — claude-opus-5-5 | $0.12 |
| Input tokens (uncached) | 4 |
| Total input tokens (incl. cache) | 25512 |
| Output tokens | 121 |
| Thinking tokens (main thread) | 0 |
| Cache read tokens | 11534 |
| Cache write tokens | 13974 |
| Cache write tokens, main thread (5m / 1h) | 0 / 13974 |
| Cache hit ratio | 0.4521 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 25512 | 36 | 11534 | 13974 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 85 | 0 | 0 |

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
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.59 |

## Session 2 — 2026-12-08T07:28:42.398Z → 2026-12-08T07:35:42.124Z

Session id: `66b5bb62-dcb0-4f6e-82cf-488c25a23049`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 6m 59s | 7m 00s | 6m 53s | 0.0s | 0.0s | 6m 59s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 49 | 1.9s | 25.3s | 39.6s | 39.6s | 0 |
| orchestrator | 49 | 1.9s | 25.3s | 39.6s | 39.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 38 | 7.4s | 0.5s |
| Read | orchestrator | 26 | 1.5s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T07:29:37.380Z | 0.5s | 15427 | false | false |
| Bash | orchestrator | 2026-12-08T07:31:01.440Z | 0.4s | 5728 | false | false |
| Read | orchestrator | 2026-12-08T07:28:50.408Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T07:28:42.851Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T07:29:13.604Z | 0.2s | 34958 | false | false |
| Bash | orchestrator | 2026-12-08T07:28:48.987Z | 0.2s | 1372 | false | false |
| Read | orchestrator | 2026-12-08T07:29:02.059Z | 0.2s | 35031 | false | false |
| Read | orchestrator | 2026-12-08T07:29:05.041Z | 0.2s | 49464 | false | false |
| Bash | orchestrator | 2026-12-08T07:34:29.188Z | 0.2s | 2808 | false | false |
| Bash | orchestrator | 2026-12-08T07:34:02.382Z | 0.2s | 1478 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.04 |
| Cost — claude-opus-5-5 | $5.04 |
| Input tokens (uncached) | 98 |
| Total input tokens (incl. cache) | 9661995 |
| Output tokens | 43756 |
| Thinking tokens (main thread) | 32638 |
| Cache read tokens | 9376345 |
| Cache write tokens | 285552 |
| Cache write tokens, main thread (5m / 1h) | 0 / 285552 |
| Cache hit ratio | 0.9704 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 98 | 9661995 | 496 | 9376345 | 285552 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 43260 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 65 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.6 |
