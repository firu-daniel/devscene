# Run analytics — chore_run_gates_git_and_parallel_tests

## Whole run

| Measure | Value |
|---|---|
| Sessions | 11 (0 incomplete) |
| Engine / planning node sessions | 0 / 11 |
| Span | 19m 59s |
| Wall | 20m 10s |
| Session wall, summed over sessions | 19m 43s |
| Active | 18m 26s |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| No session open | 1m 43s |
| Cost | $17.42 |
| Input tokens (uncached) | 168 |
| Total input tokens (incl. cache) | 11478574 |
| Output tokens | 133368 |
| Thinking tokens (main thread) | 47026 |
| Cache read tokens | 9881539 |
| Cache write tokens | 1596867 |
| Cache write tokens, main thread (5m / 1h) | 0 / 1596867 |
| Cache hit ratio | 0.8609 |
| Requests | 84 |
| Request latency p50 / p90 / p99 / max | 2.9s / 23.2s / 1m 16s / 1m 16s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 20 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | 2-plan_writer — agent started by the run driver — 7m 10s (session 2) |
| Rate-limit peak | seven_day 0.09 |

Wall runs from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round. Span runs from the first session's start to the last session's end, stopped time included, so Wall can exceed it. Overlapping time counts once. Wall is Active plus Idle plus No session open, the last being the driver's own work, such as gate rounds and function nodes. A session recorded without a work interval counts by its own span. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 1.3s | 1.3s | 0.0s | 3.0s | $0.14 |
| 2 | 2-plan_writer | 7m 10s | 7m 10s | 0.0s | 7m 12s | $4.54 |
| 3 | 3-architecture_review | 1m 16s | 1m 16s | 0.0s | 1m 19s | $2.24 |
| 4 | 4-plan_review | 2m 50s | 2m 50s | 0.0s | 2m 52s | $3.53 |
| 5 | 5-implement | 1m 09s | 1m 09s | 0.0s | 1m 11s | $0.80 |
| 6 | 6-implement | 1m 29s | 1m 29s | 0.0s | 1m 31s | $0.82 |
| 7 | 7-implement | 2m 04s | 2m 04s | 0.0s | 2m 06s | $2.10 |
| 8 | 8-implement | 1m 55s | 1m 55s | 0.0s | 1m 56s | $0.91 |
| 9 | 9-implement | 54.5s | 54.5s | 0.0s | 56.3s | $0.95 |
| 10 | 10-implement | 36.6s | 36.6s | 0.0s | 38.4s | $1.07 |
| 11 | 11-implement | 13.5s | 13.5s | 0.0s | 15.1s | $0.33 |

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

## Session 1 — 2026-12-23T14:02:35.260Z → 2026-12-23T14:02:36.572Z

Session id: `af98a7bf-b378-41d0-932f-498d5a202fae`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1.3s | 3.0s | 2.9s | 0.0s | 0.0s | 1.3s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 0.9s | 0.9s | 0.9s | 0.9s | 0 |
| orchestrator | 2 | 0.9s | 0.9s | 0.9s | 0.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-23T14:02:35.260Z | 0.0s | 4226 | false | false |
| Read | orchestrator | 2026-12-23T14:02:35.612Z | 0.0s | 6429 | false | false |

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
| Total input tokens (incl. cache) | 28396 |
| Output tokens | 214 |
| Thinking tokens (main thread) | 0 |
| Cache read tokens | 12044 |
| Cache write tokens | 16348 |
| Cache write tokens, main thread (5m / 1h) | 0 / 16348 |
| Cache hit ratio | 0.4241 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 28396 | 36 | 12044 | 16348 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 178 | 0 | 0 |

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
| Time to first token | 1.6s |
| Rate-limit peak | seven_day 0.09 |

## Session 2 — 2026-12-23T14:02:47.104Z → 2026-12-23T14:09:57.915Z

Session id: `6b55c5e5-716e-47c1-a6a5-6bbf62df65e8`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 7m 10s | 7m 12s | 6m 31s | 0.0s | 0.0s | 7m 10s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 17 | 7.0s | 36.7s | 1m 16s | 1m 16s | 0 |
| orchestrator | 17 | 7.0s | 36.7s | 1m 16s | 1m 16s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 98 | 2m 59s | 38.6s |
| Read | orchestrator | 7 | 0.0s | 0.0s |
| Write | orchestrator | 10 | 0.3s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:07:12.579Z | 38.6s | 1674 | false | false |
| Bash | orchestrator | 2026-12-23T14:07:13.108Z | 38.4s | 1790 | true | false |
| Bash | orchestrator | 2026-12-23T14:07:13.446Z | 38.1s | 4355 | false | false |
| Bash | orchestrator | 2026-12-23T14:07:11.573Z | 22.4s | 2980 | false | false |
| Bash | orchestrator | 2026-12-23T14:07:10.806Z | 15.8s | 1123 | false | false |
| Bash | orchestrator | 2026-12-23T14:07:09.883Z | 4.6s | 1272 | false | false |
| Bash | orchestrator | 2026-12-23T14:03:44.572Z | 1.7s | 196 | true | false |
| Bash | orchestrator | 2026-12-23T14:03:43.892Z | 1.2s | 219 | true | false |
| Bash | orchestrator | 2026-12-23T14:04:44.892Z | 0.9s | 7885 | false | false |
| Bash | orchestrator | 2026-12-23T14:03:45.719Z | 0.6s | 727 | true | true |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.54 |
| Cost — claude-opus-5-6 | $4.54 |
| Input tokens (uncached) | 34 |
| Total input tokens (incl. cache) | 3813001 |
| Output tokens | 48800 |
| Thinking tokens (main thread) | 22223 |
| Cache read tokens | 3454274 |
| Cache write tokens | 358693 |
| Cache write tokens, main thread (5m / 1h) | 0 / 358693 |
| Cache hit ratio | 0.9059 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 34 | 3813001 | 119 | 3454274 | 358693 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 48681 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 9 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 116 |
| Time to first token | 1.8s |
| Rate-limit peak | seven_day 0.09 |

## Session 3 — 2026-12-23T14:10:01.111Z → 2026-12-23T14:11:18.016Z

Session id: `98c92630-a36d-4acf-a61f-0df4473f3816`

Planning node: `3-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 16s | 1m 19s | 1m 17s | 0.0s | 0.0s | 1m 16s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 9 | 2.7s | 16.4s | 16.4s | 16.4s | 0 |
| orchestrator | 9 | 2.7s | 16.4s | 16.4s | 16.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 19 | 4.8s | 0.7s |
| Read | orchestrator | 30 | 0.2s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:10:39.245Z | 0.7s | 31 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:37.173Z | 0.5s | 17602 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:35.594Z | 0.4s | 2211 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:03.179Z | 0.3s | 6606 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:01.111Z | 0.3s | 1601 | true | false |
| Bash | orchestrator | 2026-12-23T14:10:36.132Z | 0.3s | 6724 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:03.707Z | 0.2s | 1430 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:02.587Z | 0.2s | 2409 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:07.814Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:46.222Z | 0.1s | 3195 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.24 |
| Cost — claude-opus-5-6 | $2.24 |
| Input tokens (uncached) | 18 |
| Total input tokens (incl. cache) | 1445440 |
| Output tokens | 9656 |
| Thinking tokens (main thread) | 3780 |
| Cache read tokens | 1219581 |
| Cache write tokens | 225841 |
| Cache write tokens, main thread (5m / 1h) | 0 / 225841 |
| Cache hit ratio | 0.8437 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 18 | 1445440 | 66 | 1219581 | 225841 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 9590 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 51 |
| Time to first token | 2.4s |
| Rate-limit peak | seven_day 0.09 |

## Session 4 — 2026-12-23T14:10:01.229Z → 2026-12-23T14:12:51.436Z

Session id: `f206d42e-5b22-4907-b810-636d247d1477`

Planning node: `4-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 50s | 2m 52s | 2m 52s | 0.0s | 0.0s | 2m 50s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 3.0s | 30.2s | 34.9s | 34.9s | 0 |
| orchestrator | 11 | 3.0s | 30.2s | 34.9s | 34.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 38 | 9.1s | 0.8s |
| Read | orchestrator | 42 | 0.7s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:11:02.758Z | 0.8s | 6602 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:29.149Z | 0.7s | 12166 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:01.423Z | 0.3s | 15545 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:03.244Z | 0.3s | 2876 | false | false |
| Bash | orchestrator | 2026-12-23T14:12:05.900Z | 0.3s | 3155 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:13.140Z | 0.3s | 8202 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:01.229Z | 0.3s | 2223 | false | false |
| Bash | orchestrator | 2026-12-23T14:10:55.254Z | 0.3s | 635 | false | false |
| Read | orchestrator | 2026-12-23T14:11:04.969Z | 0.3s | 87325 | false | false |
| Bash | orchestrator | 2026-12-23T14:11:06.831Z | 0.2s | 8336 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $3.53 |
| Cost — claude-opus-5-6 | $3.53 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 2304030 |
| Output tokens | 21108 |
| Thinking tokens (main thread) | 10915 |
| Cache read tokens | 1964100 |
| Cache write tokens | 339908 |
| Cache write tokens, main thread (5m / 1h) | 0 / 339908 |
| Cache hit ratio | 0.8525 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 2304030 | 467 | 1964100 | 339908 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 20641 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 5 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 82 |
| Time to first token | 2.6s |
| Rate-limit peak | seven_day 0.09 |

## Session 5 — 2026-12-23T14:13:20.245Z → 2026-12-23T14:14:29.684Z

Session id: `bd74f51b-0fde-46d3-bac3-254f9e34af56`

Planning node: `5-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 09s | 1m 11s | 48.1s | 0.0s | 0.0s | 1m 09s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 7 | 1.6s | 5.9s | 5.9s | 5.9s | 0 |
| orchestrator | 7 | 1.6s | 5.9s | 5.9s | 5.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 12 | 1m 01s | 18.4s |
| Edit | orchestrator | 8 | 0.2s | 0.0s |
| Read | orchestrator | 4 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:13:54.570Z | 18.4s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:13:54.917Z | 18.3s | 25 | false | false |
| Bash | orchestrator | 2026-12-23T14:13:55.153Z | 18.1s | 79 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:18.148Z | 3.8s | 541 | false | false |
| Bash | orchestrator | 2026-12-23T14:13:35.497Z | 0.7s | 727 | true | true |
| Bash | orchestrator | 2026-12-23T14:13:22.202Z | 0.3s | 24460 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:23.493Z | 0.2s | 276 | true | false |
| Bash | orchestrator | 2026-12-23T14:13:53.141Z | 0.2s | 217 | true | false |
| Bash | orchestrator | 2026-12-23T14:13:53.636Z | 0.2s | 217 | true | false |
| Bash | orchestrator | 2026-12-23T14:13:54.093Z | 0.2s | 297 | true | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.80 |
| Cost — claude-opus-5-6 | $0.80 |
| Input tokens (uncached) | 14 |
| Total input tokens (incl. cache) | 465464 |
| Output tokens | 6452 |
| Thinking tokens (main thread) | 468 |
| Cache read tokens | 391400 |
| Cache write tokens | 74050 |
| Cache write tokens, main thread (5m / 1h) | 0 / 74050 |
| Cache hit ratio | 0.8409 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 14 | 465464 | 854 | 391400 | 74050 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5598 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 25 |
| Time to first token | 1.8s |
| Rate-limit peak | seven_day 0.09 |

## Session 6 — 2026-12-23T14:14:38.080Z → 2026-12-23T14:16:07.724Z

Session id: `6991dc24-c66b-4fd0-984e-71ba75862a50`

Planning node: `6-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 29s | 1m 31s | 51.9s | 0.0s | 0.0s | 1m 29s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 7 | 1.6s | 6.5s | 6.5s | 6.5s | 0 |
| orchestrator | 7 | 1.6s | 6.5s | 6.5s | 6.5s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 1m 53s | 22.0s |
| Edit | orchestrator | 9 | 0.3s | 0.0s |
| Read | orchestrator | 4 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:15:32.391Z | 22.0s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:15:32.726Z | 21.9s | 32 | false | false |
| Bash | orchestrator | 2026-12-23T14:15:33.014Z | 21.7s | 79 | false | false |
| Bash | orchestrator | 2026-12-23T14:15:31.911Z | 15.9s | 766 | false | false |
| Bash | orchestrator | 2026-12-23T14:15:31.382Z | 13.4s | 8198 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:51.194Z | 12.9s | 7074 | false | false |
| Bash | orchestrator | 2026-12-23T14:15:57.047Z | 4.1s | 537 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:39.462Z | 0.3s | 691 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:50.699Z | 0.2s | 4351 | false | false |
| Bash | orchestrator | 2026-12-23T14:14:43.105Z | 0.2s | 11863 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.82 |
| Cost — claude-opus-5-6 | $0.82 |
| Input tokens (uncached) | 14 |
| Total input tokens (incl. cache) | 485156 |
| Output tokens | 7075 |
| Thinking tokens (main thread) | 813 |
| Cache read tokens | 410987 |
| Cache write tokens | 74155 |
| Cache write tokens, main thread (5m / 1h) | 0 / 74155 |
| Cache hit ratio | 0.8471 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 14 | 485156 | 857 | 410987 | 74155 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 6218 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 25 |
| Time to first token | 1.8s |
| Rate-limit peak | seven_day 0.09 |

## Session 7 — 2026-12-23T14:16:15.971Z → 2026-12-23T14:18:20.910Z

Session id: `67a1da8c-dec5-4897-8286-c2403917bcb5`

Planning node: `7-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 04s | 2m 06s | 2m 00s | 0.0s | 0.0s | 2m 04s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 8 | 3.1s | 31.8s | 31.8s | 31.8s | 0 |
| orchestrator | 8 | 3.1s | 31.8s | 31.8s | 31.8s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 16 | 35.3s | 7.0s |
| Edit | orchestrator | 11 | 0.3s | 0.0s |
| Read | orchestrator | 12 | 0.0s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:17:58.071Z | 7.0s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:17:58.650Z | 6.6s | 8450 | false | false |
| Bash | orchestrator | 2026-12-23T14:17:59.129Z | 6.1s | 20 | false | false |
| Bash | orchestrator | 2026-12-23T14:17:59.559Z | 5.7s | 107 | false | false |
| Bash | orchestrator | 2026-12-23T14:18:09.203Z | 3.0s | 541 | false | false |
| Bash | orchestrator | 2026-12-23T14:18:09.764Z | 2.6s | 727 | true | true |
| Bash | orchestrator | 2026-12-23T14:17:57.406Z | 2.4s | 4693 | false | false |
| Bash | orchestrator | 2026-12-23T14:16:21.832Z | 0.3s | 8172 | false | false |
| Bash | orchestrator | 2026-12-23T14:16:15.971Z | 0.2s | 66 | false | false |
| Bash | orchestrator | 2026-12-23T14:16:30.494Z | 0.1s | 13469 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.10 |
| Cost — claude-opus-5-6 | $2.10 |
| Input tokens (uncached) | 16 |
| Total input tokens (incl. cache) | 1197557 |
| Output tokens | 16287 |
| Thinking tokens (main thread) | 4362 |
| Cache read tokens | 1000770 |
| Cache write tokens | 196771 |
| Cache write tokens, main thread (5m / 1h) | 0 / 196771 |
| Cache hit ratio | 0.8357 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 16 | 1197557 | 919 | 1000770 | 196771 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 15368 | 0 | 0 |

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
| Rate-limit peak | seven_day 0.09 |

## Session 8 — 2026-12-23T14:18:28.989Z → 2026-12-23T14:20:24.449Z

Session id: `2fd2bbe9-2c6a-423e-8b43-6f546455e2cc`

Planning node: `8-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 55s | 1m 56s | 1m 37s | 0.0s | 0.0s | 1m 55s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 7 | 2.0s | 28.1s | 28.1s | 28.1s | 0 |
| orchestrator | 7 | 2.0s | 28.1s | 28.1s | 28.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 15 | 1m 03s | 12.5s |
| Read | orchestrator | 3 | 0.0s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:20:06.419Z | 12.5s | 539 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:06.756Z | 12.4s | 31 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:07.002Z | 12.2s | 150 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:05.841Z | 8.3s | 767 | false | false |
| Bash | orchestrator | 2026-12-23T14:19:56.800Z | 5.9s | 1321 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:05.266Z | 5.9s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:19:56.330Z | 4.6s | 2036 | false | false |
| Bash | orchestrator | 2026-12-23T14:18:28.989Z | 0.2s | 66 | false | false |
| Bash | orchestrator | 2026-12-23T14:18:30.803Z | 0.2s | 24847 | false | false |
| Bash | orchestrator | 2026-12-23T14:18:34.531Z | 0.2s | 21901 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.91 |
| Cost — claude-opus-5-6 | $0.91 |
| Input tokens (uncached) | 14 |
| Total input tokens (incl. cache) | 452591 |
| Output tokens | 13033 |
| Thinking tokens (main thread) | 3197 |
| Cache read tokens | 381462 |
| Cache write tokens | 71115 |
| Cache write tokens, main thread (5m / 1h) | 0 / 71115 |
| Cache hit ratio | 0.8428 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 14 | 452591 | 765 | 381462 | 71115 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 12268 | 0 | 0 |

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
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.09 |

## Session 9 — 2026-12-23T14:20:33.442Z → 2026-12-23T14:21:28.029Z

Session id: `f76a382e-c34a-4bf6-a0a1-cf2cfbf6a37c`

Planning node: `9-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 54.5s | 56.3s | 45.7s | 0.0s | 0.0s | 54.5s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 7 | 2.6s | 6.9s | 6.9s | 6.9s | 0 |
| orchestrator | 7 | 2.6s | 6.9s | 6.9s | 6.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 27.6s | 9.6s |
| Edit | orchestrator | 7 | 0.1s | 0.0s |
| Read | orchestrator | 5 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:21:11.558Z | 9.6s | 540 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:12.467Z | 9.4s | 3658 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:10.981Z | 6.6s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:33.442Z | 0.3s | 755 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:38.667Z | 0.2s | 2280 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:47.558Z | 0.2s | 12285 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:41.544Z | 0.2s | 23528 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:39.467Z | 0.2s | 24674 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:35.694Z | 0.2s | 24310 | false | false |
| Bash | orchestrator | 2026-12-23T14:20:55.371Z | 0.1s | 9843 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.95 |
| Cost — claude-opus-5-6 | $0.95 |
| Input tokens (uncached) | 14 |
| Total input tokens (incl. cache) | 544870 |
| Output tokens | 5800 |
| Thinking tokens (main thread) | 918 |
| Cache read tokens | 452450 |
| Cache write tokens | 92406 |
| Cache write tokens, main thread (5m / 1h) | 0 / 92406 |
| Cache hit ratio | 0.8304 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 14 | 544870 | 75 | 452450 | 92406 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5725 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 24 |
| Time to first token | 1.7s |
| Rate-limit peak | seven_day 0.09 |

## Session 10 — 2026-12-23T14:21:36.216Z → 2026-12-23T14:22:12.843Z

Session id: `8e0e6fdb-cf9f-4fb6-8215-42bfdb8a08f9`

Planning node: `10-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 36.6s | 38.4s | 26.8s | 0.0s | 0.0s | 36.6s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 6 | 1.7s | 5.9s | 5.9s | 5.9s | 0 |
| orchestrator | 6 | 1.7s | 5.9s | 5.9s | 5.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 21.4s | 8.2s |
| Read | orchestrator | 7 | 0.3s | 0.3s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:21:53.781Z | 8.2s | 540 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:53.299Z | 5.6s | 1040 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:04.033Z | 2.5s | 444 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:04.509Z | 2.3s | 3042 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:03.558Z | 1.3s | 444 | false | false |
| Read | orchestrator | 2026-12-23T14:21:39.425Z | 0.3s | 87325 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:49.967Z | 0.2s | 2267 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:42.963Z | 0.2s | 16004 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:52.819Z | 0.2s | 2677 | false | false |
| Bash | orchestrator | 2026-12-23T14:21:36.216Z | 0.2s | 66 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.07 |
| Cost — claude-opus-5-6 | $1.07 |
| Input tokens (uncached) | 12 |
| Total input tokens (incl. cache) | 619585 |
| Output tokens | 3205 |
| Thinking tokens (main thread) | 230 |
| Cache read tokens | 506441 |
| Cache write tokens | 113132 |
| Cache write tokens, main thread (5m / 1h) | 0 / 113132 |
| Cache hit ratio | 0.8174 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 12 | 619585 | 66 | 506441 | 113132 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 3139 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 19 |
| Time to first token | 1.8s |
| Rate-limit peak | seven_day 0.09 |

## Session 11 — 2026-12-23T14:22:21.187Z → 2026-12-23T14:22:34.694Z

Session id: `c88988e2-ef97-48ee-bf60-99e0f118c336`

Planning node: `11-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 13.5s | 15.1s | 14.2s | 0.0s | 0.0s | 13.5s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 3 | 2.4s | 6.7s | 6.7s | 6.7s | 0 |
| orchestrator | 3 | 2.4s | 6.7s | 6.7s | 6.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 4 | 1.3s | 0.6s |
| Read | orchestrator | 3 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-23T14:22:27.327Z | 0.6s | 1737 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:26.221Z | 0.2s | 672 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:21.187Z | 0.2s | 66 | false | false |
| Bash | orchestrator | 2026-12-23T14:22:23.577Z | 0.1s | 7296 | false | false |
| Read | orchestrator | 2026-12-23T14:22:21.855Z | 0.0s | 3690 | false | false |
| Read | orchestrator | 2026-12-23T14:22:22.429Z | 0.0s | 38410 | false | false |
| Read | orchestrator | 2026-12-23T14:22:22.904Z | 0.0s | 6429 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.33 |
| Cost — claude-opus-5-6 | $0.33 |
| Input tokens (uncached) | 6 |
| Total input tokens (incl. cache) | 122484 |
| Output tokens | 1738 |
| Thinking tokens (main thread) | 120 |
| Cache read tokens | 88030 |
| Cache write tokens | 34448 |
| Cache write tokens, main thread (5m / 1h) | 0 / 34448 |
| Cache hit ratio | 0.7187 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 6 | 122484 | 40 | 88030 | 34448 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 1698 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 8 |
| Time to first token | 1.6s |
| Rate-limit peak | seven_day 0.09 |
