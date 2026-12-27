# Run analytics — feat_terminal_review_round_ui_test_plan_on_graphs

## Whole run

| Measure | Value |
|---|---|
| Sessions | 10 (0 incomplete) |
| Engine / planning node sessions | 0 / 10 |
| Span | 17m 24s |
| Wall | 17m 48s |
| Session wall, summed over sessions | 20m 26s |
| Active | 16m 45s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| No session open | 1m 02s |
| Cost | $24.58 |
| Input tokens (uncached) | 178 |
| Total input tokens (incl. cache) | 15981073 |
| Output tokens | 162272 |
| Thinking tokens (main thread) | 52569 |
| Cache read tokens | 13654961 |
| Cache write tokens | 2325934 |
| Cache write tokens, main thread (5m / 1h) | 0 / 2325934 |
| Cache hit ratio | 0.8544 |
| Requests | 89 |
| Request latency p50 / p90 / p99 / max | 3.2s / 15.5s / 1m 34s / 1m 34s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 22 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | 2-plan_writer — agent started by the run driver — 6m 50s (session 2) |
| Rate-limit peak | seven_day 0.5 |

Wall runs from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round. Span runs from the first session's start to the last session's end, stopped time included, so Wall can exceed it. Overlapping time counts once. Wall is Active plus Idle plus No session open, the last being the driver's own work, such as gate rounds and function nodes. A session recorded without a work interval counts by its own span. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 1.4s | 1.4s | 0.0s | 3.3s | $0.14 |
| 2 | 2-plan_writer | 6m 50s | 6m 50s | 0.0s | 6m 52s | $5.72 |
| 3 | 3-architecture_review | 1m 44s | 1m 44s | 0.0s | 1m 47s | $2.85 |
| 4 | 4-plan_review | 2m 22s | 2m 22s | 0.0s | 2m 25s | $4.19 |
| 5 | 5-plan_writer | 56.2s | 56.2s | 0.0s | 58.2s | $0.71 |
| 6 | 6-architecture_review | 1m 14s | 1m 14s | 0.0s | 1m 16s | $2.26 |
| 7 | 7-plan_review | 3m 28s | 3m 28s | 0.0s | 3m 31s | $4.23 |
| 8 | 8-plan_writer | 1m 54s | 1m 54s | 0.0s | 1m 55s | $1.44 |
| 9 | 9-architecture_review | 43.8s | 43.8s | 0.0s | 45.2s | $1.79 |
| 10 | 10-plan_review | 1m 10s | 1m 10s | 0.0s | 1m 12s | $1.24 |

## Network refusals

10 of 10 sessions scanned.

No refused network call.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No Run gates round log was scanned.

## Session 1 — 2026-12-27T05:45:21.221Z → 2026-12-27T05:45:22.624Z

Session id: `40aba6a1-efe6-4ce2-bbb3-8eb49ffa4cba`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1.4s | 3.3s | 3.1s | 0.0s | 0.0s | 1.4s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 1.2s | 1.2s | 1.2s | 1.2s | 0 |
| orchestrator | 2 | 1.2s | 1.2s | 1.2s | 1.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-27T05:45:21.221Z | 0.0s | 5472 | false | false |
| Read | orchestrator | 2026-12-27T05:45:21.385Z | 0.0s | 6429 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.14 |
| Cost — claude-opus-5-6 | $0.14 |
| Input tokens (uncached) | 4 |
| Total input tokens (incl. cache) | 27479 |
| Output tokens | 226 |
| Thinking tokens (main thread) | 0 |
| Cache read tokens | 11045 |
| Cache write tokens | 16430 |
| Cache write tokens, main thread (5m / 1h) | 0 / 16430 |
| Cache hit ratio | 0.4019 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 27479 | 36 | 11045 | 16430 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 190 | 0 | 0 |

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
| Time to first token | 1.9s |
| Rate-limit peak | seven_day 0.49 |

## Session 2 — 2026-12-27T05:45:35.468Z → 2026-12-27T05:52:26.142Z

Session id: `5f9cfabe-67c8-4c1c-bdf4-8de9b04a447d`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 6m 50s | 6m 52s | 6m 49s | 0.0s | 0.0s | 6m 50s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 16 | 2.7s | 37.5s | 1m 34s | 1m 34s | 0 |
| orchestrator | 16 | 2.7s | 37.5s | 1m 34s | 1m 34s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 64 | 13.5s | 0.4s |
| Edit | orchestrator | 1 | 0.0s | 0.0s |
| Read | orchestrator | 16 | 0.1s | 0.0s |
| Write | orchestrator | 21 | 0.7s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:47:58.796Z | 0.4s | 1052 | false | false |
| Bash | orchestrator | 2026-12-27T05:48:00.094Z | 0.3s | 3315 | false | false |
| Bash | orchestrator | 2026-12-27T05:45:35.468Z | 0.3s | 1285 | false | false |
| Bash | orchestrator | 2026-12-27T05:48:09.028Z | 0.3s | 28058 | false | false |
| Bash | orchestrator | 2026-12-27T05:49:18.966Z | 0.3s | 8714 | false | false |
| Bash | orchestrator | 2026-12-27T05:45:43.628Z | 0.3s | 2251 | false | false |
| Bash | orchestrator | 2026-12-27T05:49:16.996Z | 0.3s | 2340 | false | false |
| Bash | orchestrator | 2026-12-27T05:49:15.680Z | 0.2s | 934 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:14.322Z | 0.2s | 585 | false | false |
| Bash | orchestrator | 2026-12-27T05:48:36.779Z | 0.2s | 7114 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.72 |
| Cost — claude-opus-5-6 | $5.72 |
| Input tokens (uncached) | 32 |
| Total input tokens (incl. cache) | 4467547 |
| Output tokens | 54868 |
| Thinking tokens (main thread) | 17386 |
| Cache read tokens | 3988811 |
| Cache write tokens | 478704 |
| Cache write tokens, main thread (5m / 1h) | 0 / 478704 |
| Cache hit ratio | 0.8928 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 32 | 4467547 | 831 | 3988811 | 478704 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 54037 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 3 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 103 |
| Time to first token | 2.2s |
| Rate-limit peak | seven_day 0.49 |

## Session 3 — 2026-12-27T05:52:29.792Z → 2026-12-27T05:54:14.136Z

Session id: `936e336a-2bc9-49b6-ac65-cccb8df76c8d`

Planning node: `3-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 44s | 1m 47s | 1m 46s | 0.0s | 0.0s | 1m 44s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 9 | 3.3s | 15.5s | 15.5s | 15.5s | 0 |
| orchestrator | 9 | 3.3s | 15.5s | 15.5s | 15.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 28 | 6.2s | 0.4s |
| Read | orchestrator | 35 | 0.2s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:53:13.951Z | 0.4s | 8861 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:48.871Z | 0.3s | 2025 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:29.792Z | 0.3s | 15556 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:44.940Z | 0.2s | 4226 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:38.067Z | 0.2s | 2288 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:36.871Z | 0.2s | 29884 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:38.689Z | 0.2s | 24000 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:15.581Z | 0.2s | 8583 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:40.459Z | 0.2s | 20895 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:23.898Z | 0.2s | 24028 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.85 |
| Cost — claude-opus-5-6 | $2.85 |
| Input tokens (uncached) | 18 |
| Total input tokens (incl. cache) | 1667639 |
| Output tokens | 14285 |
| Thinking tokens (main thread) | 3790 |
| Cache read tokens | 1381289 |
| Cache write tokens | 286332 |
| Cache write tokens, main thread (5m / 1h) | 0 / 286332 |
| Cache hit ratio | 0.8283 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 18 | 1667639 | 491 | 1381289 | 286332 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 13794 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 65 |
| Time to first token | 3.0s |
| Rate-limit peak | seven_day 0.49 |

## Session 4 — 2026-12-27T05:52:29.579Z → 2026-12-27T05:54:51.832Z

Session id: `490e1c89-2662-4d12-ad26-0bec0f7421a8`

Planning node: `4-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 22s | 2m 25s | 2m 23s | 0.0s | 0.0s | 2m 22s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 7.4s | 13.7s | 27.5s | 27.5s | 0 |
| orchestrator | 11 | 7.4s | 13.7s | 27.5s | 27.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 54 | 11.1s | 0.4s |
| Read | orchestrator | 15 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:53:51.852Z | 0.4s | 5363 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:29.579Z | 0.3s | 2268 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:53.815Z | 0.3s | 2340 | false | false |
| Bash | orchestrator | 2026-12-27T05:54:41.000Z | 0.3s | 1312 | false | false |
| Bash | orchestrator | 2026-12-27T05:54:06.946Z | 0.3s | 24037 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:52.491Z | 0.2s | 934 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:54.381Z | 0.2s | 9304 | false | false |
| Bash | orchestrator | 2026-12-27T05:52:56.653Z | 0.2s | 25271 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:50.843Z | 0.2s | 4109 | false | false |
| Bash | orchestrator | 2026-12-27T05:53:09.052Z | 0.2s | 28239 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.19 |
| Cost — claude-opus-5-6 | $4.19 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 2842201 |
| Output tokens | 18434 |
| Thinking tokens (main thread) | 7389 |
| Cache read tokens | 2425681 |
| Cache write tokens | 416498 |
| Cache write tokens, main thread (5m / 1h) | 0 / 416498 |
| Cache hit ratio | 0.8535 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 2842201 | 374 | 2425681 | 416498 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 18060 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 5 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 71 |
| Time to first token | 2.8s |
| Rate-limit peak | seven_day 0.49 |

## Session 5 — 2026-12-27T05:55:00.872Z → 2026-12-27T05:55:57.073Z

Session id: `c0b16e46-b936-4eb4-85c4-cd22a657310c`

Planning node: `5-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 56.2s | 58.2s | 56.2s | 0.0s | 0.0s | 56.2s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 9 | 1.8s | 5.6s | 5.6s | 5.6s | 0 |
| orchestrator | 9 | 1.8s | 5.6s | 5.6s | 5.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 13 | 3.3s | 0.3s |
| Read | orchestrator | 7 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:55:44.365Z | 0.3s | 336 | true | false |
| Bash | orchestrator | 2026-12-27T05:55:28.411Z | 0.3s | 2340 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:09.445Z | 0.3s | 14780 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:26.869Z | 0.3s | 934 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:03.991Z | 0.3s | 3974 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:10.547Z | 0.2s | 12275 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:08.252Z | 0.2s | 2239 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:25.448Z | 0.2s | 478 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:15.542Z | 0.2s | 3866 | false | false |
| Bash | orchestrator | 2026-12-27T05:55:51.260Z | 0.1s | 7493 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.71 |
| Cost — claude-opus-5-6 | $0.71 |
| Input tokens (uncached) | 18 |
| Total input tokens (incl. cache) | 520280 |
| Output tokens | 7434 |
| Thinking tokens (main thread) | 771 |
| Cache read tokens | 461198 |
| Cache write tokens | 59064 |
| Cache write tokens, main thread (5m / 1h) | 0 / 59064 |
| Cache hit ratio | 0.8864 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 18 | 520280 | 816 | 461198 | 59064 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 6618 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 22 |
| Time to first token | 2.0s |
| Rate-limit peak | seven_day 0.49 |

## Session 6 — 2026-12-27T05:56:00.276Z → 2026-12-27T05:57:14.511Z

Session id: `91ef941c-a07b-4726-bc10-ca26887dab2b`

Planning node: `6-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 14s | 1m 16s | 1m 16s | 0.0s | 0.0s | 1m 14s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 8 | 3.3s | 9.4s | 9.4s | 9.4s | 0 |
| orchestrator | 8 | 3.3s | 9.4s | 9.4s | 9.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 13 | 2.8s | 0.3s |
| Read | orchestrator | 26 | 0.2s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:56:00.276Z | 0.3s | 11286 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:35.107Z | 0.2s | 8741 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:58.151Z | 0.2s | 8083 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:43.139Z | 0.2s | 8927 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:07.312Z | 0.2s | 23167 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:56.088Z | 0.2s | 5474 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:36.696Z | 0.2s | 12887 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:06.259Z | 0.2s | 22898 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:37.846Z | 0.2s | 2287 | false | false |
| Bash | orchestrator | 2026-12-27T05:56:44.386Z | 0.2s | 18142 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.26 |
| Cost — claude-opus-5-6 | $2.26 |
| Input tokens (uncached) | 16 |
| Total input tokens (incl. cache) | 1381917 |
| Output tokens | 9909 |
| Thinking tokens (main thread) | 3180 |
| Cache read tokens | 1152860 |
| Cache write tokens | 229041 |
| Cache write tokens, main thread (5m / 1h) | 0 / 229041 |
| Cache hit ratio | 0.8342 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 16 | 1381917 | 435 | 1152860 | 229041 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 9474 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 41 |
| Time to first token | 2.6s |
| Rate-limit peak | seven_day 0.49 |

## Session 7 — 2026-12-27T05:56:00.997Z → 2026-12-27T05:59:29.561Z

Session id: `f6f3e162-8522-49d0-b94c-6b35f62089f5`

Planning node: `7-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 28s | 3m 31s | 3m 27s | 0.0s | 0.0s | 3m 28s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 4.3s | 32.9s | 37.0s | 37.0s | 0 |
| orchestrator | 11 | 4.3s | 32.9s | 37.0s | 37.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 51 | 1m 08s | 8.3s |
| Read | orchestrator | 59 | 0.4s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:58:39.007Z | 8.3s | 2258 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:38.488Z | 8.1s | 2214 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:39.829Z | 7.5s | 31 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:40.587Z | 6.7s | 1624 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:41.158Z | 6.2s | 525 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:42.254Z | 5.1s | 13100 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:42.778Z | 4.5s | 2008 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:43.213Z | 4.1s | 4683 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:43.607Z | 3.6s | 11711 | false | false |
| Bash | orchestrator | 2026-12-27T05:58:44.037Z | 3.2s | 8944 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.23 |
| Cost — claude-opus-5-6 | $4.23 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 2763746 |
| Output tokens | 27147 |
| Thinking tokens (main thread) | 11173 |
| Cache read tokens | 2361297 |
| Cache write tokens | 402427 |
| Cache write tokens, main thread (5m / 1h) | 0 / 402427 |
| Cache hit ratio | 0.8544 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 2763746 | 129 | 2361297 | 402427 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 27018 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 5 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 112 |
| Time to first token | 3.3s |
| Rate-limit peak | seven_day 0.49 |

## Session 8 — 2026-12-27T05:59:37.990Z → 2026-12-27T06:01:32.402Z

Session id: `d2950bb6-7860-41d6-bfbb-0e73ec1adcfb`

Planning node: `8-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 54s | 1m 55s | 1m 54s | 0.0s | 0.0s | 1m 54s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 9 | 3.2s | 24.1s | 24.1s | 24.1s | 0 |
| orchestrator | 9 | 3.2s | 24.1s | 24.1s | 24.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 2.5s | 0.3s |
| Edit | orchestrator | 10 | 0.2s | 0.0s |
| Read | orchestrator | 27 | 0.2s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T05:59:37.990Z | 0.3s | 77 | false | false |
| Bash | orchestrator | 2026-12-27T05:59:42.585Z | 0.3s | 12035 | false | false |
| Bash | orchestrator | 2026-12-27T06:00:11.729Z | 0.2s | 21484 | false | false |
| Bash | orchestrator | 2026-12-27T05:59:48.028Z | 0.2s | 4425 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:26.371Z | 0.2s | 8208 | false | false |
| Bash | orchestrator | 2026-12-27T06:00:48.944Z | 0.2s | 8485 | false | false |
| Bash | orchestrator | 2026-12-27T05:59:59.312Z | 0.2s | 2408 | false | false |
| Bash | orchestrator | 2026-12-27T06:00:59.356Z | 0.2s | 1402 | false | false |
| Bash | orchestrator | 2026-12-27T06:00:42.527Z | 0.1s | 1283 | false | false |
| Bash | orchestrator | 2026-12-27T05:59:46.736Z | 0.1s | 727 | true | true |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.44 |
| Cost — claude-opus-5-6 | $1.44 |
| Input tokens (uncached) | 18 |
| Total input tokens (incl. cache) | 833115 |
| Output tokens | 14955 |
| Thinking tokens (main thread) | 4675 |
| Cache read tokens | 708009 |
| Cache write tokens | 125088 |
| Cache write tokens, main thread (5m / 1h) | 0 / 125088 |
| Cache hit ratio | 0.8498 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 18 | 833115 | 796 | 708009 | 125088 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 14159 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 50 |
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.49 |

## Session 9 — 2026-12-27T06:01:34.321Z → 2026-12-27T06:02:18.193Z

Session id: `9d64ecd4-4072-4d21-a5fd-e69eadd53776`

Planning node: `9-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 43.8s | 45.2s | 44.4s | 0.0s | 0.0s | 43.8s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 6 | 2.3s | 8.2s | 8.2s | 8.2s | 0 |
| orchestrator | 6 | 2.3s | 8.2s | 8.2s | 8.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 13 | 2.3s | 0.3s |
| Read | orchestrator | 23 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T06:01:34.321Z | 0.3s | 77 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:55.383Z | 0.2s | 1933 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:02.083Z | 0.2s | 1123 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:02.657Z | 0.1s | 1928 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:04.333Z | 0.1s | 5526 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:04.667Z | 0.1s | 1687 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:43.516Z | 0.1s | 554 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:38.487Z | 0.1s | 402 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:51.169Z | 0.1s | 16579 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:43.962Z | 0.1s | 8500 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.79 |
| Cost — claude-opus-5-6 | $1.79 |
| Input tokens (uncached) | 12 |
| Total input tokens (incl. cache) | 817282 |
| Output tokens | 5875 |
| Thinking tokens (main thread) | 1253 |
| Cache read tokens | 624131 |
| Cache write tokens | 193139 |
| Cache write tokens, main thread (5m / 1h) | 0 / 193139 |
| Cache hit ratio | 0.7637 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 12 | 817282 | 62 | 624131 | 193139 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5813 | 0 | 0 |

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
| Rate-limit peak | seven_day 0.5 |

## Session 10 — 2026-12-27T06:01:35.595Z → 2026-12-27T06:02:45.922Z

Session id: `fa908569-6898-406a-beff-16c114fca8b5`

Planning node: `10-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 10s | 1m 12s | 1m 12s | 0.0s | 0.0s | 1m 10s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 8 | 2.9s | 15.0s | 15.0s | 15.0s | 0 |
| orchestrator | 8 | 2.9s | 15.0s | 15.0s | 15.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 30 | 5.5s | 0.3s |
| Read | orchestrator | 14 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-27T06:02:15.289Z | 0.3s | 2340 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:35.595Z | 0.3s | 8977 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:13.957Z | 0.2s | 934 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:45.445Z | 0.2s | 846 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:16.063Z | 0.2s | 10166 | false | false |
| Bash | orchestrator | 2026-12-27T06:02:16.966Z | 0.2s | 4773 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:42.700Z | 0.1s | 2194 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:43.178Z | 0.1s | 1913 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:37.363Z | 0.1s | 6645 | false | false |
| Bash | orchestrator | 2026-12-27T06:01:45.732Z | 0.1s | 520 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.24 |
| Cost — claude-opus-5-6 | $1.24 |
| Input tokens (uncached) | 16 |
| Total input tokens (incl. cache) | 659867 |
| Output tokens | 9139 |
| Thinking tokens (main thread) | 2952 |
| Cache read tokens | 540640 |
| Cache write tokens | 119211 |
| Cache write tokens, main thread (5m / 1h) | 0 / 119211 |
| Cache hit ratio | 0.8193 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 16 | 659867 | 391 | 540640 | 119211 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 8748 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 46 |
| Time to first token | 2.6s |
| Rate-limit peak | seven_day 0.5 |
