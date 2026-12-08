# Run analytics — chore_gate_6a_report_only

## Whole run

| Measure | Value |
|---|---|
| Sessions | 9 (0 incomplete) |
| Engine / planning node sessions | 1 / 8 |
| Span | 1h09m |
| Wall | 1h08m |
| Session wall, summed over sessions | 1h09m |
| Active | 1h08m |
| Host-suspended | 0.0s |
| Idle | 0.0s |
| Cost | $20.97 |
| Input tokens (uncached) | 638 |
| Total input tokens (incl. cache) | 39969863 |
| Output tokens | 157996 |
| Thinking tokens (main thread) | 35587 |
| Cache read tokens | 38546488 |
| Cache write tokens | 1422737 |
| Cache write tokens, main thread (5m / 1h) | 0 / 994506 |
| Cache hit ratio | 0.9644 |
| Requests | 314 |
| Request latency p50 / p90 / p99 / max | 1.5s / 6.9s / 20.2s / 48.4s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 8 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | devscene:branch-reviewer — Phase B branch review — 2m 50s (session 9) |
| Rate-limit peak | seven_day 0.1 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 1 | 1-screen_review | 1.4s | 1.4s | 0.0s | 3.0s | $0.09 |
| 2 | 2-plan_writer | 5m 46s | 5m 46s | 0.0s | 5m 47s | $3.29 |
| 3 | 3-architecture_review | 56.5s | 56.5s | 0.0s | 57.5s | $1.01 |
| 4 | 4-plan_review | 3m 13s | 3m 13s | 0.0s | 3m 14s | $2.48 |
| 5 | 5-implement | 1m 21s | 1m 21s | 0.0s | 1m 22s | $0.87 |
| 6 | 6-implement | 1m 37s | 1m 37s | 0.0s | 1m 38s | $0.82 |
| 7 | 7-implement | 1m 20s | 1m 20s | 0.0s | 1m 21s | $0.82 |
| 8 | 8-generate | 51.6s | 51.6s | 0.0s | 52.6s | $0.97 |

## Network refusals

9 of 9 sessions scanned.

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
| Wait (every run of task_round_1) | 42m 25s |
| Gate rows | 32 (complete) |
| Test files — full | 236 files, 19880.4 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| full | 1 | ok | 0 s |
| full | 2a | ok | 2 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 1 s |
| full | 2d | ok | 0 s |
| full | 2e | ok | 0 s |
| full | 3a | ok | 0 s |
| full | 3b | ok | 2 s |
| full | 3g | ok | 0 s |
| full | 3h | ok | 1 s |
| full | 4 | ok | 2493 s |
| full | 6a | ok | 2 s |
| full | 6b | ok | 1 s |
| full | 6c | ok | 0 s |
| full | 6d | ok | 3 s |
| full | 6e | ok | 0 s |
| full | 6f | ok | 0 s |
| full | 11 | ok | 19 s |
| full | 13a | ok | 0 s |
| full | 13b | ok | 1 s |
| full | 13c | ok | 19 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 0 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 7 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 1 s |
| full | 13j | ok | 70 s |
| full | 14a | ok | 9 s |
| full | 14c | ok | 7 s |
| full | 14d | SKIPPED | 0 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 236)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 871.1 | 21 | 0 |
| test/remote-run.test.mjs | pass | 767.1 | 132 | 0 |
| test/doctor.test.mjs | pass | 759.7 | 1 | 0 |
| test/watcher-remote-job.test.mjs | pass | 698.4 | 29 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 678.9 | 27 | 0 |
| test/remote-control.test.mjs | pass | 662.9 | 83 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 645.5 | 17 | 0 |
| test/remote-control-review.test.mjs | pass | 599.1 | 33 | 0 |
| test/watcher-run-profile.test.mjs | pass | 527.7 | 21 | 0 |
| test/flow-walker.test.mjs | pass | 507.2 | 16 | 0 |

## Session 1 — 2026-12-08T14:24:51.964Z → 2026-12-08T14:24:53.434Z

Session id: `3034c86a-afa2-401b-9f20-3c30278da933`

Planning node: `1-screen_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1.4s | 3.0s | 2.9s | 0.0s | 0.0s | 1.4s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 2 | 1.4s | 1.4s | 1.4s | 1.4s | 0 |
| orchestrator | 2 | 1.4s | 1.4s | 1.4s | 1.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Read | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-08T14:24:51.964Z | 0.0s | 2773 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.09 |
| Cost — claude-opus-5-5 | $0.09 |
| Input tokens (uncached) | 4 |
| Total input tokens (incl. cache) | 24261 |
| Output tokens | 212 |
| Thinking tokens (main thread) | 85 |
| Cache read tokens | 14151 |
| Cache write tokens | 10106 |
| Cache write tokens, main thread (5m / 1h) | 0 / 10106 |
| Cache hit ratio | 0.5833 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 4 | 24261 | 24 | 14151 | 10106 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 188 | 0 | 0 |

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
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.09 |

## Session 2 — 2026-12-08T14:25:13.926Z → 2026-12-08T14:31:00.431Z

Session id: `a0513b03-9b65-4b47-93bf-694243fc5c0d`

Planning node: `2-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 46s | 5m 47s | 5m 26s | 0.0s | 0.0s | 5m 46s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 37 | 1.8s | 12.5s | 48.4s | 48.4s | 0 |
| orchestrator | 37 | 1.8s | 12.5s | 48.4s | 48.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 26 | 20.7s | 3.8s |
| Edit | orchestrator | 8 | 0.6s | 0.1s |
| Read | orchestrator | 20 | 1.1s | 0.3s |
| Write | orchestrator | 4 | 0.1s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:27:41.732Z | 3.8s | 2171 | false | false |
| Bash | orchestrator | 2026-12-08T14:28:38.570Z | 1.7s | 2107 | true | false |
| Bash | orchestrator | 2026-12-08T14:28:35.040Z | 1.6s | 31 | false | false |
| Bash | orchestrator | 2026-12-08T14:25:14.339Z | 1.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:25:31.921Z | 1.0s | 2185 | false | false |
| Bash | orchestrator | 2026-12-08T14:25:50.832Z | 0.9s | 7134 | false | false |
| Bash | orchestrator | 2026-12-08T14:25:35.436Z | 0.8s | 3446 | false | false |
| Bash | orchestrator | 2026-12-08T14:26:00.811Z | 0.7s | 8653 | false | false |
| Bash | orchestrator | 2026-12-08T14:27:22.690Z | 0.7s | 31 | false | false |
| Bash | orchestrator | 2026-12-08T14:25:23.753Z | 0.7s | 858 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $3.29 |
| Cost — claude-opus-5-5 | $3.29 |
| Input tokens (uncached) | 74 |
| Total input tokens (incl. cache) | 5130746 |
| Output tokens | 37211 |
| Thinking tokens (main thread) | 14849 |
| Cache read tokens | 4935495 |
| Cache write tokens | 195177 |
| Cache write tokens, main thread (5m / 1h) | 0 / 195177 |
| Cache hit ratio | 0.9619 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 74 | 5130746 | 401 | 4935495 | 195177 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 36810 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 59 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.09 |

## Session 3 — 2026-12-08T14:31:02.325Z → 2026-12-08T14:31:58.867Z

Session id: `7386315c-d5da-4ddd-b7e8-fd891a211bc2`

Planning node: `3-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 56.5s | 57.5s | 55.1s | 0.0s | 0.0s | 56.5s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 12 | 1.8s | 7.3s | 11.0s | 11.0s | 0 |
| orchestrator | 12 | 1.8s | 7.3s | 11.0s | 11.0s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 7 | 2.6s | 0.5s |
| Read | orchestrator | 12 | 0.4s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:31:19.956Z | 0.5s | 5289 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:37.839Z | 0.5s | 2966 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:02.654Z | 0.4s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:49.029Z | 0.3s | 31 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:05.226Z | 0.3s | 9959 | false | false |
| Read | orchestrator | 2026-12-08T14:31:13.370Z | 0.3s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:40.990Z | 0.2s | 683 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:11.476Z | 0.2s | 685 | true | false |
| Write | orchestrator | 2026-12-08T14:31:51.169Z | 0.0s | 223 | false | false |
| Read | orchestrator | 2026-12-08T14:31:05.875Z | 0.0s | 10572 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.01 |
| Cost — claude-opus-5-5 | $1.01 |
| Input tokens (uncached) | 24 |
| Total input tokens (incl. cache) | 799827 |
| Output tokens | 6246 |
| Thinking tokens (main thread) | 2454 |
| Cache read tokens | 707039 |
| Cache write tokens | 92764 |
| Cache write tokens, main thread (5m / 1h) | 0 / 92764 |
| Cache hit ratio | 0.884 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 24 | 799827 | 102 | 707039 | 92764 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 6144 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 21 |
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.1 |

## Session 4 — 2026-12-08T14:31:02.229Z → 2026-12-08T14:34:15.755Z

Session id: `46f3b37c-243e-432a-b94a-34be1ff30633`

Planning node: `4-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 3m 13s | 3m 14s | 3m 06s | 0.0s | 0.0s | 3m 13s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 31 | 1.9s | 11.4s | 22.7s | 22.7s | 0 |
| orchestrator | 31 | 1.9s | 11.4s | 22.7s | 22.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 26 | 8.5s | 0.5s |
| Read | orchestrator | 16 | 0.5s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:32:27.422Z | 0.5s | 3721 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:04.885Z | 0.4s | 8071 | true | false |
| Bash | orchestrator | 2026-12-08T14:31:02.568Z | 0.4s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:49.059Z | 0.4s | 7798 | false | false |
| Bash | orchestrator | 2026-12-08T14:32:03.894Z | 0.3s | 1704 | false | false |
| Bash | orchestrator | 2026-12-08T14:31:25.202Z | 0.3s | 7678 | false | false |
| Bash | orchestrator | 2026-12-08T14:32:31.934Z | 0.3s | 3402 | false | false |
| Bash | orchestrator | 2026-12-08T14:33:46.130Z | 0.3s | 741 | false | false |
| Bash | orchestrator | 2026-12-08T14:32:09.308Z | 0.3s | 7511 | false | false |
| Bash | orchestrator | 2026-12-08T14:32:06.247Z | 0.3s | 7032 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.48 |
| Cost — claude-opus-5-5 | $2.48 |
| Input tokens (uncached) | 62 |
| Total input tokens (incl. cache) | 3677078 |
| Output tokens | 20769 |
| Thinking tokens (main thread) | 11532 |
| Cache read tokens | 3506574 |
| Cache write tokens | 170442 |
| Cache write tokens, main thread (5m / 1h) | 0 / 170442 |
| Cache hit ratio | 0.9536 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 62 | 3677078 | 1057 | 3506574 | 170442 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 19712 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 44 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.1 |

## Session 5 — 2026-12-08T14:34:37.126Z → 2026-12-08T14:35:58.442Z

Session id: `e43de794-d267-4792-87bf-ed63cd2746d3`

Planning node: `5-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 21s | 1m 22s | 1m 02s | 0.0s | 0.0s | 1m 21s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 15 | 1.3s | 2.6s | 7.3s | 7.3s | 0 |
| orchestrator | 15 | 1.3s | 2.6s | 7.3s | 7.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 7 | 19.8s | 17.8s |
| Edit | orchestrator | 12 | 0.2s | 0.0s |
| Read | orchestrator | 8 | 0.3s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:35:22.955Z | 17.8s | 839 | false | false |
| Bash | orchestrator | 2026-12-08T14:34:37.126Z | 0.5s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:35:46.996Z | 0.4s | 3139 | false | false |
| Bash | orchestrator | 2026-12-08T14:35:43.459Z | 0.3s | 3113 | false | false |
| Bash | orchestrator | 2026-12-08T14:35:19.505Z | 0.2s | 1606 | true | false |
| Read | orchestrator | 2026-12-08T14:34:39.320Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T14:34:43.795Z | 0.1s | 3928 | false | false |
| Bash | orchestrator | 2026-12-08T14:34:50.042Z | 0.1s | 447 | false | false |
| Edit | orchestrator | 2026-12-08T14:35:14.783Z | 0.0s | 114 | false | false |
| Edit | orchestrator | 2026-12-08T14:34:59.679Z | 0.0s | 114 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.87 |
| Cost — claude-opus-5-5 | $0.87 |
| Input tokens (uncached) | 30 |
| Total input tokens (incl. cache) | 880807 |
| Output tokens | 7503 |
| Thinking tokens (main thread) | 629 |
| Cache read tokens | 811404 |
| Cache write tokens | 69373 |
| Cache write tokens, main thread (5m / 1h) | 0 / 69373 |
| Cache hit ratio | 0.9212 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 30 | 880807 | 230 | 811404 | 69373 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 7273 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 28 |
| Time to first token | 1.3s |
| Rate-limit peak | seven_day 0.1 |

## Session 6 — 2026-12-08T14:36:05.972Z → 2026-12-08T14:37:43.272Z

Session id: `b27ab6b6-0e3a-4fb9-ac39-4f073bccf4b1`

Planning node: `6-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 37s | 1m 38s | 1m 16s | 0.0s | 0.0s | 1m 37s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 17 | 1.3s | 6.9s | 8.7s | 8.7s | 0 |
| orchestrator | 17 | 1.3s | 6.9s | 8.7s | 8.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 14 | 38.7s | 9.7s |
| Edit | orchestrator | 5 | 0.1s | 0.0s |
| Read | orchestrator | 6 | 3.8s | 3.8s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:37:02.921Z | 9.7s | 541 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:14.318Z | 5.4s | 839 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:14.869Z | 5.3s | 74 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:15.370Z | 4.8s | 39 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:02.220Z | 4.4s | 3252 | false | false |
| Read | orchestrator | 2026-12-08T14:37:15.970Z | 3.8s | 3843 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:23.315Z | 3.8s | 768 | false | false |
| Bash | orchestrator | 2026-12-08T14:36:53.454Z | 3.3s | 1159 | false | false |
| Bash | orchestrator | 2026-12-08T14:36:21.503Z | 0.3s | 13916 | false | false |
| Bash | orchestrator | 2026-12-08T14:36:16.810Z | 0.3s | 9420 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.82 |
| Cost — claude-opus-5-5 | $0.82 |
| Input tokens (uncached) | 34 |
| Total input tokens (incl. cache) | 949472 |
| Output tokens | 8782 |
| Thinking tokens (main thread) | 1274 |
| Cache read tokens | 891449 |
| Cache write tokens | 57989 |
| Cache write tokens, main thread (5m / 1h) | 0 / 57989 |
| Cache hit ratio | 0.9389 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 34 | 949472 | 269 | 891449 | 57989 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 8513 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 27 |
| Time to first token | 1.5s |
| Rate-limit peak | seven_day 0.1 |

## Session 7 — 2026-12-08T14:37:51.350Z → 2026-12-08T14:39:12.010Z

Session id: `9b41a43e-c38c-490f-8577-01634d50ccf5`

Planning node: `7-implement`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 20s | 1m 21s | 1m 06s | 0.0s | 0.0s | 1m 20s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 1.5s | 4.9s | 7.9s | 7.9s | 0 |
| orchestrator | 14 | 1.5s | 4.9s | 7.9s | 7.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 15 | 23.8s | 12.3s |
| Edit | orchestrator | 1 | 0.0s | 0.0s |
| Read | orchestrator | 3 | 0.3s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:38:38.871Z | 12.3s | 540 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:38.070Z | 7.8s | 839 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:24.734Z | 0.6s | 355 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:29.237Z | 0.5s | 229 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:28.483Z | 0.4s | 568 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:19.410Z | 0.3s | 987 | false | false |
| Read | orchestrator | 2026-12-08T14:37:53.336Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T14:37:51.350Z | 0.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:05.727Z | 0.2s | 933 | false | false |
| Bash | orchestrator | 2026-12-08T14:38:33.948Z | 0.2s | 269 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.82 |
| Cost — claude-opus-5-5 | $0.82 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 887726 |
| Output tokens | 7360 |
| Thinking tokens (main thread) | 1286 |
| Cache read tokens | 824736 |
| Cache write tokens | 62962 |
| Cache write tokens, main thread (5m / 1h) | 0 / 62962 |
| Cache hit ratio | 0.929 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 887726 | 196 | 824736 | 62962 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 7164 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 20 |
| Time to first token | 1.2s |
| Rate-limit peak | seven_day 0.1 |

## Session 8 — 2026-12-08T14:39:30.396Z → 2026-12-08T14:40:22.059Z

Session id: `8686d77d-3c3c-43e4-a743-e8c6a99b2279`

Planning node: `8-generate`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 51.6s | 52.6s | 50.7s | 0.0s | 0.0s | 51.6s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 13 | 2.0s | 5.8s | 8.1s | 8.1s | 0 |
| orchestrator | 13 | 2.0s | 5.8s | 8.1s | 8.1s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 2.2s | 0.3s |
| Read | orchestrator | 10 | 0.3s | 0.2s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:39:54.658Z | 0.3s | 1382 | false | false |
| Read | orchestrator | 2026-12-08T14:39:37.576Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:30.875Z | 0.2s | 53 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:58.600Z | 0.2s | 4937 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:46.725Z | 0.2s | 13125 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:33.873Z | 0.2s | 1157 | false | false |
| Bash | orchestrator | 2026-12-08T14:40:02.187Z | 0.2s | 2540 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:31.326Z | 0.1s | 5752 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:44.306Z | 0.1s | 2252 | false | false |
| Bash | orchestrator | 2026-12-08T14:39:43.404Z | 0.1s | 25110 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.97 |
| Cost — claude-opus-5-5 | $0.97 |
| Input tokens (uncached) | 26 |
| Total input tokens (incl. cache) | 885481 |
| Output tokens | 5535 |
| Thinking tokens (main thread) | 1440 |
| Cache read tokens | 797868 |
| Cache write tokens | 87587 |
| Cache write tokens, main thread (5m / 1h) | 0 / 87587 |
| Cache hit ratio | 0.9011 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 26 | 885481 | 143 | 797868 | 87587 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 5392 | 0 | 0 |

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
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.1 |

## Session 9 — 2026-12-08T14:40:36.442Z → 2026-12-08T15:34:32.372Z

Session id: `2b1b1698-71ab-43c1-a741-0b9745e4dbaf`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 53m 55s | 53m 57s | 10m 01s | 0.0s | 0.0s | 53m 55s | 6m 10s | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 173 | 1.5s | 4.7s | 15.4s | 16.7s | 0 |
| devscene:branch-reviewer | 27 | 3.5s | 10.7s | 15.4s | 15.4s | 0 |
| devscene:layer-implementer | 12 | 1.4s | 2.8s | 3.3s | 3.3s | 0 |
| devscene:review-plan-reviewer | 9 | 2.3s | 6.6s | 6.6s | 6.6s | 0 |
| devscene:skeptic-reviewer | 19 | 3.0s | 7.5s | 14.3s | 14.3s | 0 |
| devscene:statistics-plan-writer | 4 | 1.5s | 16.7s | 16.7s | 16.7s | 0 |
| orchestrator | 102 | 1.3s | 1.9s | 4.7s | 7.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 5 | 6m 10s | 2m 50s |
| Bash | devscene:branch-reviewer | 24 | 5.7s | 0.6s |
| Bash | devscene:layer-implementer | 10 | 6.6s | 5.1s |
| Bash | devscene:review-plan-reviewer | 9 | 1.4s | 0.1s |
| Bash | devscene:skeptic-reviewer | 17 | 3.7s | 0.6s |
| Bash | devscene:statistics-plan-writer | 5 | 0.9s | 0.2s |
| Bash | orchestrator | 145 | 44m 20s | 1m 07s |
| Edit | devscene:layer-implementer | 1 | 0.0s | 0.0s |
| Edit | orchestrator | 8 | 0.2s | 0.0s |
| Read | devscene:branch-reviewer | 12 | 0.9s | 0.2s |
| Read | devscene:layer-implementer | 3 | 0.0s | 0.0s |
| Read | devscene:review-plan-reviewer | 12 | 0.0s | 0.0s |
| Read | devscene:skeptic-reviewer | 5 | 0.0s | 0.0s |
| Read | devscene:statistics-plan-writer | 3 | 0.0s | 0.0s |
| Read | orchestrator | 16 | 2.0s | 0.3s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | devscene:branch-reviewer | 2 | 0.0s | 0.0s |
| Write | devscene:statistics-plan-writer | 1 | 0.0s | 0.0s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-08T14:51:56.760Z | 1m 07s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:54:12.178Z | 1m 04s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:57:29.053Z | 1m 03s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:50:51.225Z | 1m 03s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:53:07.136Z | 1m 02s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T15:04:55.693Z | 1m 02s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:56:24.809Z | 1m 02s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T14:59:38.986Z | 1m 02s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T15:12:21.661Z | 1m 01s | 19 | true | false |
| Bash | orchestrator | 2026-12-08T15:10:13.963Z | 1m 01s | 19 | true | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| orchestrator | bash scripts/run-test-suite.sh --wait task_round_1 | 42 | 42m 25s |
| orchestrator | cat harness-runs/.dispatch_counter 2>/dev/null \|\| echo 0 | 5 | 0.7s |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE | 47 | 35.4s |

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:branch-reviewer | Phase B branch review | 2m 50s | 27 | 18142 | 56 | 3020305 | 2840325 | 179924 | 0.0526 |
| devscene:review-plan-reviewer | B.2 meta-review code review | 46.5s | 9 | 5034 | 20 | 495576 | 412848 | 82708 | 0.0144 |
| devscene:layer-implementer | Phase C fix finding 1 | 34.2s | 12 | 2728 | 26 | 618128 | 567459 | 50643 | 0.0106 |
| devscene:skeptic-reviewer | C2 skeptic review | 1m 28s | 19 | 8845 | 40 | 1098941 | 1024000 | 74901 | 0.0272 |
| devscene:statistics-plan-writer | D.1 branch statistics | 31.7s | 4 | 4103 | 10 | 172550 | 132485 | 40055 | 0.0098 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $10.63 |
| Cost — claude-opus-5-5 | $10.63 |
| Input tokens (uncached) | 356 |
| Total input tokens (incl. cache) | 26734465 |
| Output tokens | 64378 |
| Thinking tokens (main thread) | 2038 |
| Cache read tokens | 26057772 |
| Cache write tokens | 676337 |
| Cache write tokens, main thread (5m / 1h) | 0 / 248106 |
| Cache hit ratio | 0.9747 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 204 | 21328965 | 2230 | 21080655 | 248106 |
| sub-agents | 152 | 5405500 | 38852 | 4977117 | 428231 |
| remainder | 0 | 0 | 23296 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 4 |
| Sub-agents spawned / failed / killed | 5 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 177 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.1 |
