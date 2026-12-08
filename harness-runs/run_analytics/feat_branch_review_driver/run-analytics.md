# Run analytics — feat_branch_review_driver

## Whole run

| Measure | Value |
|---|---|
| Sessions | 11 (0 incomplete) |
| Engine / planning node sessions | 0 / 11 |
| Span | 45m 20s |
| Wall | 44m 31s |
| Session wall, summed over sessions | 50m 22s |
| Active | 44m 31s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| Cost | $35.64 |
| Input tokens (uncached) | 672 |
| Total input tokens (incl. cache) | 65995260 |
| Output tokens | 345612 |
| Thinking tokens (main thread) | 171454 |
| Cache read tokens | 64004275 |
| Cache write tokens | 1990313 |
| Cache write tokens, main thread (5m / 1h) | 0 / 1990313 |
| Cache hit ratio | 0.9698 |
| Requests | 336 |
| Request latency p50 / p90 / p99 / max | 2.2s / 15.9s / 53.7s / 1m 20s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 14 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | — |
| Rate-limit peak | seven_day 0.04 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 2.8s | 2.8s | 0.0s | 4.1s | $0.17 |
| 2 | 2-plan_writer | 20m 55s | 20m 55s | 0.0s | 20m 56s | $11.70 |
| 3 | 3-architecture_review | 2m 49s | 2m 49s | 0.0s | 2m 50s | $2.58 |
| 4 | 4-plan_review | 9m 59s | 9m 59s | 0.0s | 10m 00s | $7.76 |
| 5 | 5-plan_writer | 1m 31s | 1m 31s | 0.0s | 1m 32s | $0.82 |
| 6 | 6-architecture_review | 2m 17s | 2m 17s | 0.0s | 2m 18s | $2.48 |
| 7 | 7-plan_review | 6m 09s | 6m 09s | 0.0s | 6m 10s | $5.08 |
| 8 | 8-plan_writer | 1m 37s | 1m 37s | 0.0s | 1m 37s | $0.89 |
| 9 | 9-architecture_review | 43.4s | 43.4s | 0.0s | 44.2s | $1.21 |
| 10 | 10-plan_review | 2m 00s | 2m 00s | 0.0s | 2m 01s | $2.24 |
| 11 | 11-implement | 2m 15s | 2m 15s | 0.0s | 2m 16s | $0.71 |

## Network refusals

11 of 11 sessions scanned.

No refused network call.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No Run gates round log was scanned.

## Session 1 — 2026-12-08T10:38:16.997Z → 2026-12-08T10:38:19.855Z

Session id: `df6edbc5-1b6f-4d7d-9fed-e8c34e703fc4`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2.8s | 4.1s | 4.1s | 0.0s | 0.0s | 2.8s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 2.4s | 2.4s | 2.4s | 2.4s | 0 |
| orchestrator | 2 | 2.4s | 2.4s | 2.4s | 2.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T10:38:16.997Z | 0.0s | 9145 | false | false |
| Read | orchestrator | 2026-12-08T10:38:17.395Z | 0.0s | 10256 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.17 |
| Cost — claude-opus-5-5 | $0.17 |
| Input tokens (uncached) | 4 |
| Total input tokens (incl. cache) | 30146 |
| Output tokens | 352 |
| Thinking tokens (main thread) | 154 |
| Cache read tokens | 10521 |
| Cache write tokens | 19621 |
| Cache write tokens, main thread (5m / 1h) | 0 / 19621 |
| Cache hit ratio | 0.349 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 30146 | 22 | 10521 | 19621 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 330 | 0 | 0 |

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
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.02 |

## Session 2 — 2026-12-08T10:38:29.085Z → 2026-12-08T10:59:24.195Z

Session id: `dbc83261-62b3-403e-8e47-cf1cf8f111a6`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 20m 55s | 20m 56s | 20m 42s | 0.0s | 0.0s | 20m 55s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 98 | 2.0s | 22.1s | 1m 20s | 1m 20s | 0 |
| orchestrator | 98 | 2.0s | 22.1s | 1m 20s | 1m 20s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 70 | 13.9s | 0.7s |
| Edit | orchestrator | 6 | 0.1s | 0.0s |
| Read | orchestrator | 25 | 1.2s | 0.2s |
| Write | orchestrator | 23 | 0.6s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T10:40:05.188Z | 0.7s | 1203 | false | false |
| Bash | orchestrator | 2026-12-08T10:39:38.110Z | 0.3s | 7021 | false | false |
| Bash | orchestrator | 2026-12-08T10:40:14.693Z | 0.3s | 15036 | false | false |
| Bash | orchestrator | 2026-12-08T10:43:41.808Z | 0.2s | 2829 | false | false |
| Read | orchestrator | 2026-12-08T10:38:36.663Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T10:38:53.804Z | 0.2s | 6610 | false | false |
| Bash | orchestrator | 2026-12-08T10:38:29.388Z | 0.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T10:43:51.192Z | 0.2s | 3932 | false | false |
| Bash | orchestrator | 2026-12-08T10:38:51.461Z | 0.2s | 4726 | true | false |
| Bash | orchestrator | 2026-12-08T10:43:13.380Z | 0.2s | 2339 | false | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| orchestrator | awk '/^## Context/{c=1;next} /^## /{c=0} c{n+=NF} END{print n+0}' harness-runs/story_plans/feat_branch_review_driver_story_plan.md | 3 | 0.5s |

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $11.70 |
| Cost — claude-opus-5-5 | $11.70 |
| Input tokens (uncached) | 196 |
| Total input tokens (incl. cache) | 26780159 |
| Output tokens | 146366 |
| Thinking tokens (main thread) | 70972 |
| Cache read tokens | 26341439 |
| Cache write tokens | 438524 |
| Cache write tokens, main thread (5m / 1h) | 0 / 438524 |
| Cache hit ratio | 0.9836 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 196 | 26780159 | 1089 | 26341439 | 438524 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 145277 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 3 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 125 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.02 |

## Session 3 — 2026-12-08T10:59:25.971Z → 2026-12-08T11:02:15.235Z

Session id: `b58e9911-9458-46c9-8f10-54546db46a50`

Planning node: `3-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 49s | 2m 50s | 2m 47s | 0.0s | 0.0s | 2m 49s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 24 | 2.2s | 20.9s | 28.8s | 28.8s | 0 |
| orchestrator | 24 | 2.2s | 20.9s | 28.8s | 28.8s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 14 | 2.4s | 0.2s |
| Read | orchestrator | 35 | 1.1s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T10:59:40.693Z | 0.3s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T10:59:26.283Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T10:59:43.882Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-08T10:59:43.377Z | 0.2s | 26835 | false | false |
| Bash | orchestrator | 2026-12-08T11:00:48.658Z | 0.2s | 1568 | false | false |
| Read | orchestrator | 2026-12-08T10:59:41.645Z | 0.1s | 30738 | false | false |
| Bash | orchestrator | 2026-12-08T11:00:44.946Z | 0.1s | 2813 | false | false |
| Bash | orchestrator | 2026-12-08T11:00:31.591Z | 0.1s | 10903 | false | false |
| Bash | orchestrator | 2026-12-08T11:00:40.615Z | 0.1s | 3352 | false | false |
| Bash | orchestrator | 2026-12-08T10:59:31.473Z | 0.1s | 4020 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.58 |
| Cost — claude-opus-5-5 | $2.58 |
| Input tokens (uncached) | 48 |
| Total input tokens (incl. cache) | 3175624 |
| Output tokens | 19387 |
| Thinking tokens (main thread) | 8858 |
| Cache read tokens | 2975355 |
| Cache write tokens | 200221 |
| Cache write tokens, main thread (5m / 1h) | 0 / 200221 |
| Cache hit ratio | 0.9369 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 48 | 3175624 | 975 | 2975355 | 200221 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 18412 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 51 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.03 |

## Session 4 — 2026-12-08T10:59:25.900Z → 2026-12-08T11:09:25.128Z

Session id: `bd6561ba-e478-4343-9e08-3a65fa90a47b`

Planning node: `4-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 9m 59s | 10m 00s | 9m 53s | 0.0s | 0.0s | 9m 59s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 68 | 3.3s | 18.3s | 1m 20s | 1m 20s | 0 |
| orchestrator | 68 | 3.3s | 18.3s | 1m 20s | 1m 20s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 38 | 6.4s | 0.2s |
| Read | orchestrator | 59 | 1.5s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T10:59:26.189Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T10:59:36.609Z | 0.2s | 33750 | false | false |
| Bash | orchestrator | 2026-12-08T11:01:21.191Z | 0.2s | 3916 | false | false |
| Bash | orchestrator | 2026-12-08T11:03:45.266Z | 0.2s | 4623 | false | false |
| Read | orchestrator | 2026-12-08T10:59:49.392Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-08T10:59:47.768Z | 0.2s | 30738 | false | false |
| Read | orchestrator | 2026-12-08T10:59:44.819Z | 0.2s | 26835 | false | false |
| Read | orchestrator | 2026-12-08T10:59:45.268Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T11:03:33.454Z | 0.2s | 7347 | false | false |
| Bash | orchestrator | 2026-12-08T11:04:26.880Z | 0.2s | 2237 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $7.76 |
| Cost — claude-opus-5-5 | $7.76 |
| Input tokens (uncached) | 136 |
| Total input tokens (incl. cache) | 17516216 |
| Output tokens | 66976 |
| Thinking tokens (main thread) | 45734 |
| Cache read tokens | 17142707 |
| Cache write tokens | 373373 |
| Cache write tokens, main thread (5m / 1h) | 0 / 373373 |
| Cache hit ratio | 0.9787 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 136 | 17516216 | 1288 | 17142707 | 373373 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 65688 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 3 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 99 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.03 |

## Session 5 — 2026-12-08T11:09:33.090Z → 2026-12-08T11:11:04.884Z

Session id: `d670c6a8-ec37-47e4-94e8-1504f126a7b0`

Planning node: `5-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 31s | 1m 32s | 1m 32s | 0.0s | 0.0s | 1m 31s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 12 | 1.8s | 5.3s | 8.9s | 8.9s | 0 |
| orchestrator | 12 | 1.8s | 5.3s | 8.9s | 8.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 4 | 0.8s | 0.2s |
| Edit | orchestrator | 13 | 0.3s | 0.0s |
| Read | orchestrator | 11 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T11:09:33.595Z | 0.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T11:09:57.735Z | 0.2s | 556 | false | false |
| Bash | orchestrator | 2026-12-08T11:09:45.537Z | 0.1s | 3703 | false | false |
| Bash | orchestrator | 2026-12-08T11:09:42.209Z | 0.1s | 192 | false | false |
| Edit | orchestrator | 2026-12-08T11:10:28.118Z | 0.0s | 226 | false | false |
| Write | orchestrator | 2026-12-08T11:10:55.931Z | 0.0s | 229 | false | false |
| Edit | orchestrator | 2026-12-08T11:10:24.761Z | 0.0s | 226 | false | false |
| Edit | orchestrator | 2026-12-08T11:10:32.864Z | 0.0s | 227 | false | false |
| Edit | orchestrator | 2026-12-08T11:10:37.312Z | 0.0s | 227 | false | false |
| Edit | orchestrator | 2026-12-08T11:10:08.189Z | 0.0s | 226 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.82 |
| Cost — claude-opus-5-5 | $0.82 |
| Input tokens (uncached) | 24 |
| Total input tokens (incl. cache) | 676796 |
| Output tokens | 11778 |
| Thinking tokens (main thread) | 1962 |
| Cache read tokens | 618945 |
| Cache write tokens | 57827 |
| Cache write tokens, main thread (5m / 1h) | 0 / 57827 |
| Cache hit ratio | 0.9145 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 24 | 676796 | 790 | 618945 | 57827 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 10988 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 30 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.03 |

## Session 6 — 2026-12-08T11:11:06.528Z → 2026-12-08T11:13:24.368Z

Session id: `b5279c71-6e72-4651-b641-fb2ea9d66ec1`

Planning node: `6-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 17s | 2m 18s | 2m 17s | 0.0s | 0.0s | 2m 17s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 17 | 1.3s | 16.0s | 44.3s | 44.3s | 0 |
| orchestrator | 17 | 1.3s | 16.0s | 44.3s | 44.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 9 | 1.6s | 0.2s |
| Read | orchestrator | 35 | 1.4s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T11:11:20.646Z | 0.3s | 63425 | false | false |
| Read | orchestrator | 2026-12-08T11:11:13.439Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T11:11:07.031Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T11:11:14.443Z | 0.2s | 30738 | false | false |
| Read | orchestrator | 2026-12-08T11:11:15.493Z | 0.2s | 37628 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:32.874Z | 0.2s | 3719 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:57.196Z | 0.2s | 1818 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:39.719Z | 0.2s | 2024 | false | false |
| Read | orchestrator | 2026-12-08T11:11:14.992Z | 0.2s | 26835 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:29.699Z | 0.1s | 3871 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.48 |
| Cost — claude-opus-5-5 | $2.48 |
| Input tokens (uncached) | 34 |
| Total input tokens (incl. cache) | 2682391 |
| Output tokens | 15985 |
| Thinking tokens (main thread) | 8062 |
| Cache read tokens | 2473556 |
| Cache write tokens | 208801 |
| Cache write tokens, main thread (5m / 1h) | 0 / 208801 |
| Cache hit ratio | 0.9221 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 34 | 2682391 | 926 | 2473556 | 208801 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 15059 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 46 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.04 |

## Session 7 — 2026-12-08T11:11:06.426Z → 2026-12-08T11:17:15.765Z

Session id: `dcc03911-e5af-48d2-973c-b6065f1353ea`

Planning node: `7-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 6m 09s | 6m 10s | 6m 05s | 0.0s | 0.0s | 6m 09s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 45 | 2.9s | 16.3s | 43.3s | 43.3s | 0 |
| orchestrator | 45 | 2.9s | 16.3s | 43.3s | 43.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 39 | 6.2s | 0.2s |
| Read | orchestrator | 46 | 1.4s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T11:11:43.399Z | 0.3s | 37628 | false | false |
| Bash | orchestrator | 2026-12-08T11:11:06.798Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T11:11:33.257Z | 0.2s | 33750 | false | false |
| Read | orchestrator | 2026-12-08T11:11:40.206Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:23.277Z | 0.2s | 13636 | false | false |
| Read | orchestrator | 2026-12-08T11:11:38.755Z | 0.1s | 26835 | false | false |
| Read | orchestrator | 2026-12-08T11:11:39.258Z | 0.1s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T11:15:39.404Z | 0.1s | 1257 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:22.128Z | 0.1s | 3 | false | false |
| Bash | orchestrator | 2026-12-08T11:12:24.578Z | 0.1s | 2263 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.08 |
| Cost — claude-opus-5-5 | $5.08 |
| Input tokens (uncached) | 90 |
| Total input tokens (incl. cache) | 9678436 |
| Output tokens | 42525 |
| Thinking tokens (main thread) | 24606 |
| Cache read tokens | 9384819 |
| Cache write tokens | 293527 |
| Cache write tokens, main thread (5m / 1h) | 0 / 293527 |
| Cache hit ratio | 0.9697 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 90 | 9678436 | 1220 | 9384819 | 293527 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 41305 | 0 | 0 |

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
| Time to first token | 0.7s |
| Rate-limit peak | seven_day 0.04 |

## Session 8 — 2026-12-08T11:17:22.615Z → 2026-12-08T11:18:59.861Z

Session id: `4e1672e6-d150-461a-bff8-c2e7cf773652`

Planning node: `8-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 37s | 1m 37s | 1m 36s | 0.0s | 0.0s | 1m 37s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 18 | 1.9s | 9.0s | 9.1s | 9.1s | 0 |
| orchestrator | 18 | 1.9s | 9.0s | 9.1s | 9.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 2.3s | 0.3s |
| Edit | orchestrator | 9 | 0.2s | 0.0s |
| Read | orchestrator | 8 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T11:18:02.012Z | 0.3s | 7828 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:23.390Z | 0.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:31.366Z | 0.2s | 3965 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:34.990Z | 0.2s | 8058 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:40.575Z | 0.2s | 9850 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:52.088Z | 0.2s | 14087 | false | false |
| Bash | orchestrator | 2026-12-08T11:18:37.039Z | 0.1s | 1066 | false | false |
| Bash | orchestrator | 2026-12-08T11:17:53.283Z | 0.1s | 2575 | false | false |
| Bash | orchestrator | 2026-12-08T11:18:39.113Z | 0.1s | 184 | false | false |
| Bash | orchestrator | 2026-12-08T11:18:50.591Z | 0.1s | 6 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.89 |
| Cost — claude-opus-5-5 | $0.89 |
| Input tokens (uncached) | 36 |
| Total input tokens (incl. cache) | 1027002 |
| Output tokens | 11549 |
| Thinking tokens (main thread) | 2399 |
| Cache read tokens | 969234 |
| Cache write tokens | 57732 |
| Cache write tokens, main thread (5m / 1h) | 0 / 57732 |
| Cache hit ratio | 0.9438 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 36 | 1027002 | 955 | 969234 | 57732 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 10594 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 30 |
| Time to first token | 0.6s |
| Rate-limit peak | seven_day 0.04 |

## Session 9 — 2026-12-08T11:19:01.373Z → 2026-12-08T11:19:44.798Z

Session id: `4dbb7afe-c622-4ca6-9144-7b42a415cbc7`

Planning node: `9-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 43.4s | 44.2s | 43.0s | 0.0s | 0.0s | 43.4s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 12 | 1.6s | 4.3s | 5.9s | 5.9s | 0 |
| orchestrator | 12 | 1.6s | 4.3s | 5.9s | 5.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 8 | 1.3s | 0.3s |
| Read | orchestrator | 13 | 1.0s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T11:19:01.899Z | 0.3s | 53 | false | false |
| Read | orchestrator | 2026-12-08T11:19:16.548Z | 0.2s | 26835 | false | false |
| Read | orchestrator | 2026-12-08T11:19:25.507Z | 0.2s | 63749 | false | false |
| Read | orchestrator | 2026-12-08T11:19:27.512Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-08T11:19:26.514Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:03.503Z | 0.1s | 6475 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:09.438Z | 0.1s | 461 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:33.992Z | 0.1s | 4357 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:36.778Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:11.497Z | 0.1s | 10157 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.21 |
| Cost — claude-opus-5-5 | $1.21 |
| Input tokens (uncached) | 24 |
| Total input tokens (incl. cache) | 885549 |
| Output tokens | 4919 |
| Thinking tokens (main thread) | 1366 |
| Cache read tokens | 766280 |
| Cache write tokens | 119245 |
| Cache write tokens, main thread (5m / 1h) | 0 / 119245 |
| Cache hit ratio | 0.8653 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 24 | 885549 | 755 | 766280 | 119245 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 4164 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 23 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.04 |

## Session 10 — 2026-12-08T11:19:01.533Z → 2026-12-08T11:21:01.962Z

Session id: `f343e39f-85ad-4161-95cb-70c64c573bc4`

Planning node: `10-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 00s | 2m 01s | 1m 58s | 0.0s | 0.0s | 2m 00s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 26 | 2.2s | 6.6s | 15.3s | 15.3s | 0 |
| orchestrator | 26 | 2.2s | 6.6s | 15.3s | 15.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 22 | 3.7s | 0.2s |
| Read | orchestrator | 21 | 1.2s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T11:19:01.897Z | 0.2s | 53 | false | false |
| Read | orchestrator | 2026-12-08T11:19:15.744Z | 0.2s | 33750 | false | false |
| Read | orchestrator | 2026-12-08T11:19:50.025Z | 0.2s | 63749 | false | false |
| Read | orchestrator | 2026-12-08T11:19:51.979Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-08T11:19:51.027Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-08T11:20:06.632Z | 0.2s | 4548 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:28.104Z | 0.2s | 5218 | false | false |
| Read | orchestrator | 2026-12-08T11:19:16.296Z | 0.2s | 26835 | false | false |
| Bash | orchestrator | 2026-12-08T11:20:03.178Z | 0.2s | 2535 | false | false |
| Bash | orchestrator | 2026-12-08T11:19:03.913Z | 0.1s | 6310 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.24 |
| Cost — claude-opus-5-5 | $2.24 |
| Input tokens (uncached) | 52 |
| Total input tokens (incl. cache) | 2904651 |
| Output tokens | 13490 |
| Thinking tokens (main thread) | 5551 |
| Cache read tokens | 2726903 |
| Cache write tokens | 177696 |
| Cache write tokens, main thread (5m / 1h) | 0 / 177696 |
| Cache hit ratio | 0.9388 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 52 | 2904651 | 924 | 2726903 | 177696 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 12566 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 45 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.04 |

## Session 11 — 2026-12-08T11:21:22.268Z → 2026-12-08T11:23:37.825Z

Session id: `f4e38d36-bfba-46c9-a786-74f43b96b5cc`

Planning node: `11-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 15s | 2m 16s | 1m 34s | 0.0s | 0.0s | 2m 15s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 1.2s | 7.5s | 9.9s | 9.9s | 0 |
| orchestrator | 14 | 1.2s | 7.5s | 9.9s | 9.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 13 | 1m 53s | 35.9s |
| Edit | orchestrator | 4 | 0.2s | 0.1s |
| Read | orchestrator | 3 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T11:22:21.327Z | 35.9s | 31 | false | false |
| Bash | orchestrator | 2026-12-08T11:22:20.726Z | 35.9s | 490 | true | false |
| Bash | orchestrator | 2026-12-08T11:22:19.824Z | 35.3s | 839 | false | false |
| Bash | orchestrator | 2026-12-08T11:21:46.501Z | 1.7s | 727 | true | true |
| Bash | orchestrator | 2026-12-08T11:23:26.660Z | 1.0s | 60 | false | false |
| Bash | orchestrator | 2026-12-08T11:23:05.098Z | 0.7s | 2193 | false | false |
| Bash | orchestrator | 2026-12-08T11:23:12.198Z | 0.6s | 3214 | false | false |
| Bash | orchestrator | 2026-12-08T11:22:59.395Z | 0.5s | 1403 | false | false |
| Bash | orchestrator | 2026-12-08T11:23:25.005Z | 0.5s | 727 | true | true |
| Bash | orchestrator | 2026-12-08T11:21:26.563Z | 0.2s | 3166 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.71 |
| Cost — claude-opus-5-5 | $0.71 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 638290 |
| Output tokens | 12285 |
| Thinking tokens (main thread) | 1790 |
| Cache read tokens | 594516 |
| Cache write tokens | 43746 |
| Cache write tokens, main thread (5m / 1h) | 0 / 43746 |
| Cache hit ratio | 0.9314 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 638290 | 172 | 594516 | 43746 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 12113 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 22 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.04 |
