# Run analytics — fix_verification_probes_as_tests

## Whole run

| Measure | Value |
|---|---|
| Sessions | 2 (0 incomplete) |
| Engine / planning node sessions | 0 / 2 |
| Span | 5m 24s |
| Wall | 5m 15s |
| Session wall, summed over sessions | 5m 15s |
| Active | 5m 15s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| Cost | $3.24 |
| Input tokens (uncached) | 68 |
| Total input tokens (incl. cache) | 4666675 |
| Output tokens | 30220 |
| Thinking tokens (main thread) | 22815 |
| Cache read tokens | 4448976 |
| Cache write tokens | 217631 |
| Cache write tokens, main thread (5m / 1h) | 0 / 217631 |
| Cache hit ratio | 0.9534 |
| Requests | 33 |
| Request latency p50 / p90 / p99 / max | 2.2s / 22.1s / 1m 40s / 1m 40s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | — |
| Rate-limit peak | seven_day 0.25 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 2.3s | 2.3s | 0.0s | 3.9s | $0.12 |
| 2 | 2-plan_writer | 5m 12s | 5m 12s | 0.0s | 5m 14s | $3.12 |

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

## Session 1 — 2026-12-10T07:08:19.217Z → 2026-12-10T07:08:21.580Z

Session id: `e852aada-716b-4357-97a6-6a8ad805a178`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2.3s | 3.9s | 3.7s | 0.0s | 0.0s | 2.3s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 1.9s | 1.9s | 1.9s | 1.9s | 0 |
| orchestrator | 2 | 1.9s | 1.9s | 1.9s | 1.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-10T07:08:19.217Z | 0.0s | 6868 | false | false |
| Read | orchestrator | 2026-12-10T07:08:19.618Z | 0.0s | 10311 | false | false |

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
| Total input tokens (incl. cache) | 28932 |
| Output tokens | 286 |
| Thinking tokens (main thread) | 82 |
| Cache read tokens | 15466 |
| Cache write tokens | 13462 |
| Cache write tokens, main thread (5m / 1h) | 0 / 13462 |
| Cache hit ratio | 0.5346 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 28932 | 20 | 15466 | 13462 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 266 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 3 |
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.24 |

## Session 2 — 2026-12-10T07:08:31.080Z → 2026-12-10T07:13:43.908Z

Session id: `b6d4c2e9-8905-48e9-8d7e-dec26e588a02`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 12s | 5m 14s | 5m 09s | 0.0s | 0.0s | 5m 12s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 31 | 2.2s | 22.1s | 1m 40s | 1m 40s | 0 |
| orchestrator | 31 | 2.2s | 22.1s | 1m 40s | 1m 40s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 24 | 4.5s | 0.2s |
| Read | orchestrator | 18 | 0.9s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-10T07:08:52.863Z | 0.2s | 2379 | false | false |
| Bash | orchestrator | 2026-12-10T07:08:31.529Z | 0.2s | 60 | false | false |
| Read | orchestrator | 2026-12-10T07:08:36.153Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-10T07:09:35.197Z | 0.2s | 4928 | false | false |
| Bash | orchestrator | 2026-12-10T07:12:51.498Z | 0.2s | 1811 | false | false |
| Bash | orchestrator | 2026-12-10T07:13:17.657Z | 0.2s | 15048 | false | false |
| Bash | orchestrator | 2026-12-10T07:08:56.164Z | 0.2s | 720 | false | false |
| Bash | orchestrator | 2026-12-10T07:12:44.191Z | 0.2s | 3410 | false | false |
| Bash | orchestrator | 2026-12-10T07:13:15.270Z | 0.2s | 1136 | false | false |
| Read | orchestrator | 2026-12-10T07:08:36.655Z | 0.2s | 30738 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $3.12 |
| Cost — claude-opus-5-5 | $3.12 |
| Input tokens (uncached) | 64 |
| Total input tokens (incl. cache) | 4637743 |
| Output tokens | 29934 |
| Thinking tokens (main thread) | 22733 |
| Cache read tokens | 4433510 |
| Cache write tokens | 204169 |
| Cache write tokens, main thread (5m / 1h) | 0 / 204169 |
| Cache hit ratio | 0.956 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 64 | 4637743 | 339 | 4433510 | 204169 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 29595 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 43 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.25 |
