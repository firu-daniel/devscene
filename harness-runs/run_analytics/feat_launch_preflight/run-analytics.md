# Run analytics — feat_launch_preflight

## Whole run

| Measure | Value |
|---|---|
| Sessions | 11 (0 incomplete) |
| Engine / planning node sessions | 2 / 9 |
| Span | 3h05m |
| Wall | 3h04m |
| Session wall, summed over sessions | 3h08m |
| Active | 3h00m |
| Host-suspended | 0.0s |
| Idle | 4m 25s |
| Cost | $58.78 |
| Input tokens (uncached) | 1732 |
| Total input tokens (incl. cache) | 117929063 |
| Output tokens | 529205 |
| Thinking tokens (main thread) | 95825 |
| Cache read tokens | 113992263 |
| Cache write tokens | 3935068 |
| Cache write tokens, main thread (5m / 1h) | 0 / 1906717 |
| Cache hit ratio | 0.9666 |
| Requests | 842 |
| Request latency p50 / p90 / p99 / max | 2.0s / 7.6s / 31.4s / 1m 38s |
| Requests over the idle threshold | 0 |
| API retries | 0 |
| Permission denials | 31 |
| Sub-agents failed / killed | 0 / 0 |
| Slowest sub-agent | devscene:branch-reviewer — End-of-branch code review — 5m 58s (session 11) |
| Rate-limit peak | seven_day 0.24 |

Wall, Active, Host-suspended and Idle are the run's own: overlapping sessions' time counts once. The summed session wall counts each session's wall in full.

## Planning node sessions

| Session | Node | Wall | Active | Idle | duration_ms | Cost |
|---|---|---|---|---|---|---|
| 2 | 1-plan_writer | 11m 55s | 11m 55s | 0.0s | 11m 56s | $6.67 |
| 3 | 2-architecture_review | 1m 26s | 1m 26s | 0.0s | 1m 27s | $2.06 |
| 4 | 3-plan_review | 4m 52s | 4m 52s | 0.0s | 4m 53s | $4.33 |
| 5 | 4-plan_writer | 2m 25s | 2m 25s | 0.0s | 2m 25s | $1.17 |
| 6 | 5-architecture_review | 1m 34s | 1m 34s | 0.0s | 1m 35s | $1.75 |
| 7 | 6-plan_review | 5m 52s | 5m 52s | 0.0s | 5m 53s | $5.40 |
| 8 | 7-plan_writer | 1m 01s | 1m 01s | 0.0s | 1m 02s | $0.60 |
| 9 | 8-architecture_review | 37.0s | 37.0s | 0.0s | 38.0s | $1.17 |
| 10 | 9-plan_review | 43.3s | 43.3s | 0.0s | 44.2s | $0.50 |

## Network refusals

11 of 11 sessions scanned.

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
| Wait (every run of task_round_1) | 2h35m |
| Gate rows | 32 (complete) |
| Test files — full | 232 files, 23312.2 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| full | 1 | ok | 0 s |
| full | 2a | ok | 3 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 0 s |
| full | 2d | ok | 0 s |
| full | 2e | ok | 0 s |
| full | 3a | ok | 1 s |
| full | 3b | ok | 2 s |
| full | 3g | ok | 0 s |
| full | 3h | ok | 2 s |
| full | 4 | ok | 2881 s |
| full | 6a | FAIL | 2 s |
| full | 6b | ok | 1 s |
| full | 6c | ok | 1 s |
| full | 6d | ok | 3 s |
| full | 6e | ok | 1 s |
| full | 6f | ok | 0 s |
| full | 11 | ok | 20 s |
| full | 13a | ok | 1 s |
| full | 13b | ok | 0 s |
| full | 13c | ok | 13 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 0 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 9 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 0 s |
| full | 13j | ok | 51 s |
| full | 14a | ok | 7 s |
| full | 14c | ok | 7 s |
| full | 14d | SKIPPED | 0 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 232)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 1007.0 | 21 | 0 |
| test/remote-run.test.mjs | pass | 931.3 | 130 | 0 |
| test/doctor.test.mjs | pass | 851.5 | 1 | 0 |
| test/remote-control.test.mjs | pass | 821.8 | 83 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 816.1 | 27 | 0 |
| test/watcher-remote-job.test.mjs | pass | 810.5 | 29 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 781.4 | 17 | 0 |
| test/remote-control-review.test.mjs | pass | 751.6 | 33 | 0 |
| test/watcher-run-profile.test.mjs | pass | 632.3 | 21 | 0 |
| test/watcher-stall-reset-payloads.test.mjs | pass | 597.8 | 18 | 0 |

### Round task_round_2 — pass

| Measure | Value |
|---|---|
| Wait (every run of task_round_2) | 2h57m |
| Gate rows | 32 (complete) |
| Test files — full | 232 files, 23491.2 s summed |

| Phase | Gate | Status | Seconds |
|---|---|---|---|
| focused | 6a | ok | 1 s |
| full | 1 | ok | 1 s |
| full | 2a | ok | 3 s |
| full | 2b | ok | 0 s |
| full | 2c | ok | 0 s |
| full | 2d | ok | 1 s |
| full | 2e | ok | 0 s |
| full | 3a | ok | 0 s |
| full | 3b | ok | 3 s |
| full | 3g | ok | 0 s |
| full | 3h | ok | 2 s |
| full | 4 | ok | 2919 s |
| full | 6b | ok | 0 s |
| full | 6c | ok | 2 s |
| full | 6d | ok | 3 s |
| full | 6e | ok | 1 s |
| full | 6f | ok | 0 s |
| full | 11 | ok | 23 s |
| full | 13a | ok | 1 s |
| full | 13b | ok | 0 s |
| full | 13c | ok | 13 s |
| full | 13d | SKIPPED | 0 s |
| full | 13e | ok | 0 s |
| full | 13f | ok | 0 s |
| full | 13g | ok | 7 s |
| full | 13h | ok | 0 s |
| full | 13i | ok | 1 s |
| full | 13j | ok | 54 s |
| full | 14a | ok | 10 s |
| full | 14c | ok | 6 s |
| full | 14d | SKIPPED | 0 s |
| full | 16 | ok | 2 s |

#### Slowest test files — full (10 of 232)

| File | Status | Seconds | Tests | Failed |
|---|---|---|---|---|
| test/watcher-review-drop-payloads.test.mjs | pass | 1032.1 | 21 | 0 |
| test/remote-run.test.mjs | pass | 930.0 | 130 | 0 |
| test/doctor.test.mjs | pass | 850.5 | 1 | 0 |
| test/watcher-placeholder-host.test.mjs | pass | 845.6 | 27 | 0 |
| test/watcher-remote-job.test.mjs | pass | 834.6 | 29 | 0 |
| test/watcher-remote-dispatch.test.mjs | pass | 805.9 | 17 | 0 |
| test/remote-control.test.mjs | pass | 800.9 | 83 | 0 |
| test/remote-control-review.test.mjs | pass | 728.3 | 33 | 0 |
| test/watcher-run-profile.test.mjs | pass | 646.3 | 21 | 0 |
| test/watcher-stall-reset-payloads.test.mjs | pass | 605.6 | 18 | 0 |

## Session 1 — 2026-12-03T12:36:23.180Z → 2026-12-03T12:37:17.509Z

Session id: `a62af261-05e6-41d3-805a-78004a5ec2cc`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 54.3s | 55.4s | 48.2s | 0.0s | 0.0s | 54.3s | 3.7s | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 18 | 1.3s | 2.0s | 4.9s | 4.9s | 0 |
| devscene:prompt-injection-reviewer | 1 | 1.2s | 1.2s | 1.2s | 1.2s | 0 |
| orchestrator | 17 | 1.3s | 2.0s | 4.9s | 4.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 1 | 3.7s | 3.7s |
| Bash | orchestrator | 11 | 7.1s | 5.3s |
| Read | devscene:prompt-injection-reviewer | 2 | 0.0s | 0.0s |
| Read | orchestrator | 4 | 0.6s | 0.3s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:37:07.276Z | 5.3s | 588 | false | false |
| Read | orchestrator | 2026-12-03T12:36:26.992Z | 0.3s | 59832 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:26.591Z | 0.3s | 2008 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:29.876Z | 0.2s | 639 | false | false |
| Read | orchestrator | 2026-12-03T12:36:55.530Z | 0.2s | 29065 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:53.977Z | 0.2s | 1406 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:31.817Z | 0.2s | 149 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:45.409Z | 0.1s | 148 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:47.825Z | 0.1s | 31 | false | false |
| Bash | orchestrator | 2026-12-03T12:36:33.415Z | 0.1s | 110 | true | false |

#### Polling loops

None.

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:prompt-injection-reviewer | Screen task prompt | 3.7s | 1 | 303 | 4 | 32291 | 11195 | 21092 | 0.0686 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.11 |
| Cost — claude-opus-5-5 | $1.11 |
| Input tokens (uncached) | 40 |
| Total input tokens (incl. cache) | 1314877 |
| Output tokens | 5200 |
| Thinking tokens (main thread) | 449 |
| Cache read tokens | 1211499 |
| Cache write tokens | 103338 |
| Cache write tokens, main thread (5m / 1h) | 0 / 82246 |
| Cache hit ratio | 0.9214 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 36 | 1282586 | 774 | 1200304 | 82246 |
| sub-agents | 4 | 32291 | 303 | 11195 | 21092 |
| remainder | 0 | 0 | 4123 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 1 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 21 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.2 |

## Session 2 — 2026-12-03T12:37:28.302Z → 2026-12-03T12:49:23.829Z

Session id: `dd795746-2f32-43d3-9d9b-b7816e8b8d47`

Planning node: `1-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 11m 55s | 11m 56s | 11m 46s | 0.0s | 0.0s | 11m 55s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 52 | 2.5s | 13.9s | 1m 38s | 1m 38s | 0 |
| orchestrator | 52 | 2.5s | 13.9s | 1m 38s | 1m 38s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 34 | 9.7s | 2.1s |
| Edit | orchestrator | 9 | 0.3s | 0.0s |
| Read | orchestrator | 28 | 1.5s | 0.2s |
| Write | orchestrator | 11 | 0.4s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:42:23.148Z | 2.1s | 4666 | false | false |
| Bash | orchestrator | 2026-12-03T12:41:50.585Z | 1.0s | 2338 | false | false |
| Bash | orchestrator | 2026-12-03T12:41:38.696Z | 0.3s | 989 | false | false |
| Bash | orchestrator | 2026-12-03T12:42:17.899Z | 0.3s | 832 | false | false |
| Bash | orchestrator | 2026-12-03T12:37:28.564Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T12:42:11.477Z | 0.2s | 2901 | false | false |
| Read | orchestrator | 2026-12-03T12:37:32.763Z | 0.2s | 63749 | false | false |
| Bash | orchestrator | 2026-12-03T12:40:38.444Z | 0.2s | 6482 | false | false |
| Read | orchestrator | 2026-12-03T12:37:53.035Z | 0.2s | 28611 | false | false |
| Read | orchestrator | 2026-12-03T12:37:52.547Z | 0.2s | 30516 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $6.67 |
| Cost — claude-opus-5-5 | $6.67 |
| Input tokens (uncached) | 104 |
| Total input tokens (incl. cache) | 12024454 |
| Output tokens | 82530 |
| Thinking tokens (main thread) | 39412 |
| Cache read tokens | 11689194 |
| Cache write tokens | 335156 |
| Cache write tokens, main thread (5m / 1h) | 0 / 335156 |
| Cache hit ratio | 0.9721 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 104 | 12024454 | 599 | 11689194 | 335156 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 81931 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 1 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 83 |
| Time to first token | 1.1s |
| Rate-limit peak | seven_day 0.21 |

## Session 3 — 2026-12-03T12:49:25.491Z → 2026-12-03T12:50:51.759Z

Session id: `482a91a1-c1d4-4e75-91d7-afb3fa1191b2`

Planning node: `2-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 26s | 1m 27s | 1m 25s | 0.0s | 0.0s | 1m 26s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 2.3s | 13.9s | 15.7s | 15.7s | 0 |
| orchestrator | 14 | 2.3s | 13.9s | 15.7s | 15.7s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 10 | 1.8s | 0.3s |
| Read | orchestrator | 23 | 1.4s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:49:26.042Z | 0.3s | 49 | false | false |
| Read | orchestrator | 2026-12-03T12:49:34.256Z | 0.2s | 26134 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:11.300Z | 0.2s | 2396 | false | false |
| Read | orchestrator | 2026-12-03T12:49:32.602Z | 0.2s | 63425 | false | false |
| Read | orchestrator | 2026-12-03T12:49:34.750Z | 0.2s | 63749 | false | false |
| Read | orchestrator | 2026-12-03T12:50:15.369Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-03T12:50:14.868Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:05.813Z | 0.1s | 9958 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:20.170Z | 0.1s | 3652 | false | false |
| Bash | orchestrator | 2026-12-03T12:49:26.994Z | 0.1s | 10040 | true | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $2.06 |
| Cost — claude-opus-5-5 | $2.06 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 1731079 |
| Output tokens | 10046 |
| Thinking tokens (main thread) | 4261 |
| Cache read tokens | 1536549 |
| Cache write tokens | 194502 |
| Cache write tokens, main thread (5m / 1h) | 0 / 194502 |
| Cache hit ratio | 0.8876 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 1731079 | 880 | 1536549 | 194502 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 9166 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 35 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.21 |

## Session 4 — 2026-12-03T12:49:25.457Z → 2026-12-03T12:54:18.341Z

Session id: `26cd6618-beca-42b8-b9b5-72dcd0a38321`

Planning node: `3-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 4m 52s | 4m 53s | 4m 45s | 0.0s | 0.0s | 4m 52s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 48 | 2.5s | 10.1s | 36.6s | 36.6s | 0 |
| orchestrator | 48 | 2.5s | 10.1s | 36.6s | 36.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 37 | 7.6s | 0.3s |
| Read | orchestrator | 26 | 1.2s | 0.2s |
| Write | orchestrator | 2 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:51:51.290Z | 0.3s | 841 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:29.771Z | 0.3s | 29928 | false | false |
| Bash | orchestrator | 2026-12-03T12:49:25.823Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:40.717Z | 0.2s | 3886 | false | false |
| Bash | orchestrator | 2026-12-03T12:50:38.755Z | 0.2s | 672 | false | false |
| Bash | orchestrator | 2026-12-03T12:52:12.763Z | 0.2s | 1156 | false | false |
| Read | orchestrator | 2026-12-03T12:49:51.998Z | 0.2s | 26134 | false | false |
| Bash | orchestrator | 2026-12-03T12:53:39.416Z | 0.2s | 149 | false | false |
| Bash | orchestrator | 2026-12-03T12:52:07.813Z | 0.2s | 1569 | false | false |
| Read | orchestrator | 2026-12-03T12:50:04.294Z | 0.2s | 63749 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $4.33 |
| Cost — claude-opus-5-5 | $4.33 |
| Input tokens (uncached) | 96 |
| Total input tokens (incl. cache) | 8437232 |
| Output tokens | 33468 |
| Thinking tokens (main thread) | 13012 |
| Cache read tokens | 8184193 |
| Cache write tokens | 252943 |
| Cache write tokens, main thread (5m / 1h) | 0 / 252943 |
| Cache hit ratio | 0.97 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 96 | 8437232 | 1335 | 8184193 | 252943 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 32133 | 0 | 0 |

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
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.21 |

## Session 5 — 2026-12-03T12:54:26.143Z → 2026-12-03T12:56:51.167Z

Session id: `c13e3030-c36b-498a-aebe-79764763ad98`

Planning node: `4-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2m 25s | 2m 25s | 2m 23s | 0.0s | 0.0s | 2m 25s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 21 | 1.7s | 7.1s | 11.2s | 11.2s | 0 |
| orchestrator | 21 | 1.7s | 7.1s | 11.2s | 11.2s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 11 | 2.3s | 0.3s |
| Edit | orchestrator | 18 | 0.6s | 0.0s |
| Read | orchestrator | 9 | 0.2s | 0.0s |
| Write | orchestrator | 2 | 0.1s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:54:26.640Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T12:55:07.047Z | 0.3s | 834 | false | false |
| Bash | orchestrator | 2026-12-03T12:54:39.609Z | 0.2s | 11540 | false | false |
| Bash | orchestrator | 2026-12-03T12:54:45.154Z | 0.2s | 8353 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:16.150Z | 0.2s | 82 | false | false |
| Bash | orchestrator | 2026-12-03T12:54:30.515Z | 0.2s | 392 | false | false |
| Bash | orchestrator | 2026-12-03T12:55:15.733Z | 0.2s | 2244 | false | false |
| Bash | orchestrator | 2026-12-03T12:54:58.194Z | 0.1s | 1580 | false | false |
| Bash | orchestrator | 2026-12-03T12:54:58.823Z | 0.1s | 1483 | false | false |
| Bash | orchestrator | 2026-12-03T12:55:52.102Z | 0.1s | 366 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.17 |
| Cost — claude-opus-5-5 | $1.17 |
| Input tokens (uncached) | 42 |
| Total input tokens (incl. cache) | 1342080 |
| Output tokens | 18160 |
| Thinking tokens (main thread) | 3027 |
| Cache read tokens | 1273392 |
| Cache write tokens | 68646 |
| Cache write tokens, main thread (5m / 1h) | 0 / 68646 |
| Cache hit ratio | 0.9488 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 42 | 1342080 | 1024 | 1273392 | 68646 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 17136 | 0 | 0 |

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
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.21 |

## Session 6 — 2026-12-03T12:56:52.944Z → 2026-12-03T12:58:27.074Z

Session id: `d1e580b5-3937-41e1-a5f4-ee49bba50572`

Planning node: `5-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 34s | 1m 35s | 1m 33s | 0.0s | 0.0s | 1m 34s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 14 | 1.6s | 9.5s | 31.4s | 31.4s | 0 |
| orchestrator | 14 | 1.6s | 9.5s | 31.4s | 31.4s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 7 | 1.3s | 0.2s |
| Read | orchestrator | 26 | 1.3s | 0.3s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Read | orchestrator | 2026-12-03T12:57:10.130Z | 0.3s | 26134 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:53.383Z | 0.2s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T12:58:06.009Z | 0.2s | 902 | false | false |
| Read | orchestrator | 2026-12-03T12:57:11.181Z | 0.2s | 63749 | false | false |
| Read | orchestrator | 2026-12-03T12:57:11.683Z | 0.2s | 30738 | false | false |
| Read | orchestrator | 2026-12-03T12:57:12.183Z | 0.2s | 37628 | false | false |
| Bash | orchestrator | 2026-12-03T12:57:57.723Z | 0.1s | 9369 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:59.016Z | 0.1s | 1966 | false | false |
| Bash | orchestrator | 2026-12-03T12:57:05.141Z | 0.1s | 166 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:55.451Z | 0.1s | 8885 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.75 |
| Cost — claude-opus-5-5 | $1.75 |
| Input tokens (uncached) | 28 |
| Total input tokens (incl. cache) | 1372963 |
| Output tokens | 11011 |
| Thinking tokens (main thread) | 5781 |
| Cache read tokens | 1212010 |
| Cache write tokens | 160925 |
| Cache write tokens, main thread (5m / 1h) | 0 / 160925 |
| Cache hit ratio | 0.8828 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 28 | 1372963 | 846 | 1212010 | 160925 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 10165 | 0 | 0 |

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
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.21 |

## Session 7 — 2026-12-03T12:56:52.904Z → 2026-12-03T13:02:45.209Z

Session id: `e7502ee0-ef55-4daf-84ed-b2910e46d428`

Planning node: `6-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 5m 52s | 5m 53s | 5m 46s | 0.0s | 0.0s | 5m 52s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 53 | 2.4s | 12.1s | 43.8s | 43.8s | 0 |
| orchestrator | 53 | 2.4s | 12.1s | 43.8s | 43.8s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 35 | 7.5s | 0.3s |
| Read | orchestrator | 51 | 1.8s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T12:58:52.372Z | 0.3s | 5011 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:53.301Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T13:00:46.619Z | 0.3s | 1187 | false | false |
| Bash | orchestrator | 2026-12-03T12:58:23.036Z | 0.2s | 1906 | false | false |
| Bash | orchestrator | 2026-12-03T12:58:57.781Z | 0.2s | 8487 | false | false |
| Bash | orchestrator | 2026-12-03T12:56:58.027Z | 0.2s | 2836 | false | false |
| Read | orchestrator | 2026-12-03T12:57:48.567Z | 0.2s | 26134 | false | false |
| Bash | orchestrator | 2026-12-03T12:58:26.585Z | 0.2s | 765 | false | false |
| Bash | orchestrator | 2026-12-03T13:00:23.228Z | 0.2s | 3936 | false | false |
| Bash | orchestrator | 2026-12-03T12:59:06.298Z | 0.2s | 2528 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $5.40 |
| Cost — claude-opus-5-5 | $5.40 |
| Input tokens (uncached) | 106 |
| Total input tokens (incl. cache) | 11384408 |
| Output tokens | 39864 |
| Thinking tokens (main thread) | 22926 |
| Cache read tokens | 11086225 |
| Cache write tokens | 298077 |
| Cache write tokens, main thread (5m / 1h) | 0 / 298077 |
| Cache hit ratio | 0.9738 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 106 | 11384408 | 1159 | 11086225 | 298077 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 38705 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 2 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 88 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.21 |

## Session 8 — 2026-12-03T13:02:52.319Z → 2026-12-03T13:03:54.173Z

Session id: `dc4f4a50-a91e-4d4a-a79e-3ec25e418ff7`

Planning node: `7-plan_writer`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 1m 01s | 1m 02s | 1m 01s | 0.0s | 0.0s | 1m 01s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 13 | 1.7s | 4.9s | 7.3s | 7.3s | 0 |
| orchestrator | 13 | 1.7s | 4.9s | 7.3s | 7.3s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 8 | 1.7s | 0.3s |
| Edit | orchestrator | 8 | 0.2s | 0.0s |
| Read | orchestrator | 8 | 0.1s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T13:02:52.841Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:08.156Z | 0.2s | 426 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:13.149Z | 0.2s | 979 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:16.060Z | 0.2s | 1750 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:42.787Z | 0.2s | 4447 | false | false |
| Bash | orchestrator | 2026-12-03T13:02:56.450Z | 0.1s | 391 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:04.506Z | 0.1s | 3876 | false | false |
| Bash | orchestrator | 2026-12-03T13:02:58.673Z | 0.1s | 266 | false | false |
| Edit | orchestrator | 2026-12-03T13:03:26.123Z | 0.0s | 218 | false | false |
| Edit | orchestrator | 2026-12-03T13:03:40.142Z | 0.0s | 218 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.60 |
| Cost — claude-opus-5-5 | $0.60 |
| Input tokens (uncached) | 26 |
| Total input tokens (incl. cache) | 568905 |
| Output tokens | 7404 |
| Thinking tokens (main thread) | 1203 |
| Cache read tokens | 525851 |
| Cache write tokens | 43028 |
| Cache write tokens, main thread (5m / 1h) | 0 / 43028 |
| Cache hit ratio | 0.9243 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 26 | 568905 | 139 | 525851 | 43028 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 7265 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 26 |
| Time to first token | 0.8s |
| Rate-limit peak | seven_day 0.21 |

## Session 9 — 2026-12-03T13:03:55.918Z → 2026-12-03T13:04:32.956Z

Session id: `098a2f61-d4ae-44c0-a34d-276207f2c84a`

Planning node: `8-architecture_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 37.0s | 38.0s | 36.6s | 0.0s | 0.0s | 37.0s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 1.3s | 3.7s | 5.6s | 5.6s | 0 |
| orchestrator | 11 | 1.3s | 3.7s | 5.6s | 5.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 9 | 1.7s | 0.2s |
| Read | orchestrator | 13 | 1.1s | 0.2s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T13:03:56.441Z | 0.2s | 49 | false | false |
| Read | orchestrator | 2026-12-03T13:04:10.617Z | 0.2s | 26134 | false | false |
| Read | orchestrator | 2026-12-03T13:04:11.119Z | 0.2s | 63749 | false | false |
| Read | orchestrator | 2026-12-03T13:04:15.343Z | 0.2s | 37628 | false | false |
| Read | orchestrator | 2026-12-03T13:04:15.843Z | 0.2s | 30738 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:57.441Z | 0.2s | 5220 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:08.277Z | 0.2s | 998 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:02.440Z | 0.1s | 319 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:22.180Z | 0.1s | 5516 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:04.242Z | 0.1s | 16808 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $1.17 |
| Cost — claude-opus-5-5 | $1.17 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 812942 |
| Output tokens | 4163 |
| Thinking tokens (main thread) | 831 |
| Cache read tokens | 693919 |
| Cache write tokens | 119001 |
| Cache write tokens, main thread (5m / 1h) | 0 / 119001 |
| Cache hit ratio | 0.8536 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 812942 | 746 | 693919 | 119001 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 3417 | 0 | 0 |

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
| Time to first token | 1.0s |
| Rate-limit peak | seven_day 0.21 |

## Session 10 — 2026-12-03T13:03:55.837Z → 2026-12-03T13:04:39.152Z

Session id: `7abc28f2-8b11-4cac-8bdc-ce8680dc7741`

Planning node: `9-plan_review`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 43.3s | 44.2s | 42.5s | 0.0s | 0.0s | 43.3s | — | none |

### Idle gaps (over 120 s)

None.

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 11 | 1.9s | 5.5s | 5.9s | 5.9s | 0 |
| orchestrator | 11 | 1.9s | 5.5s | 5.9s | 5.9s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Bash | orchestrator | 9 | 1.8s | 0.3s |
| Read | orchestrator | 4 | 0.0s | 0.0s |
| Write | orchestrator | 1 | 0.0s | 0.0s |

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T13:04:21.517Z | 0.3s | 835 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:56.198Z | 0.3s | 49 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:04.917Z | 0.2s | 17066 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:10.329Z | 0.2s | 1327 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:24.753Z | 0.1s | 3166 | false | false |
| Bash | orchestrator | 2026-12-03T13:03:58.225Z | 0.1s | 5217 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:13.289Z | 0.1s | 5781 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:02.751Z | 0.1s | 40 | false | false |
| Bash | orchestrator | 2026-12-03T13:04:28.670Z | 0.1s | 31 | false | false |
| Write | orchestrator | 2026-12-03T13:04:33.574Z | 0.0s | 212 | false | false |

#### Polling loops

None.

### Sub-agents

None.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $0.50 |
| Cost — claude-opus-5-5 | $0.50 |
| Input tokens (uncached) | 22 |
| Total input tokens (incl. cache) | 450359 |
| Output tokens | 4591 |
| Thinking tokens (main thread) | 1284 |
| Cache read tokens | 409354 |
| Cache write tokens | 40983 |
| Cache write tokens, main thread (5m / 1h) | 0 / 40983 |
| Cache hit ratio | 0.909 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 22 | 450359 | 695 | 409354 | 40983 |
| sub-agents | 0 | 0 | 0 | 0 | 0 |
| remainder | 0 | 0 | 3896 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 0 |
| Sub-agents spawned / failed / killed | 0 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 15 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.21 |

## Session 11 — 2026-12-03T13:04:58.583Z → 2026-12-03T15:41:57.264Z

Session id: `c53e3cab-2aa7-4a24-84a5-a9dcccab24b2`

### Time

| Wall | duration_ms | duration_api_ms | Host-suspended | Idle | Active | Sub-agents (union) | Suspend source |
|---|---|---|---|---|---|---|---|
| 2h36m | 2h36m | 44m 56s | 0.0s | 4m 25s | 2h32m | 47m 39s | none |

### Idle gaps (over 120 s)

| Start | Length | Context | Class |
|---|---|---|---|
| 2026-12-03T13:14:37.271Z | 4m 25s | devscene:layer-implementer | tool_running |

### Request latency

| Context | Requests | p50 | p90 | p99 | Max | Over threshold |
|---|---|---|---|---|---|---|
| all | 587 | 2.0s | 7.2s | 22.4s | 58.4s | 0 |
| devscene:architecture-reviewer | 25 | 2.3s | 9.0s | 12.4s | 12.4s | 0 |
| devscene:branch-reviewer | 54 | 3.1s | 13.5s | 26.4s | 26.4s | 0 |
| devscene:layer-implementer | 292 | 2.2s | 6.7s | 28.4s | 58.4s | 0 |
| devscene:review-plan-reviewer | 12 | 2.6s | 7.1s | 12.5s | 12.5s | 0 |
| devscene:skeptic-reviewer | 34 | 2.7s | 13.6s | 18.7s | 18.7s | 0 |
| devscene:statistics-plan-writer | 5 | 2.2s | 17.7s | 17.7s | 17.7s | 0 |
| devscene:test-fix-plan-writer | 11 | 2.0s | 5.9s | 6.5s | 6.5s | 0 |
| orchestrator | 154 | 1.3s | 2.2s | 7.5s | 10.6s | 0 |

### Tool time

| Tool | Context | Calls | Total | Max |
|---|---|---|---|---|
| Agent — sub-agent wall time | orchestrator | 22 | 47m 39s | 5m 58s |
| Bash | devscene:architecture-reviewer | 20 | 3.7s | 0.2s |
| Bash | devscene:branch-reviewer | 43 | 10.0s | 1.0s |
| Bash | devscene:layer-implementer | 223 | 12m 09s | 4m 25s |
| Bash | devscene:review-plan-reviewer | 11 | 2.1s | 0.2s |
| Bash | devscene:skeptic-reviewer | 34 | 7.2s | 0.3s |
| Bash | devscene:statistics-plan-writer | 6 | 1.3s | 0.3s |
| Bash | devscene:test-fix-plan-writer | 14 | 2.7s | 0.3s |
| Bash | orchestrator | 208 | 5h36m | 6m 10s |
| Edit | devscene:layer-implementer | 146 | 5.3s | 0.1s |
| Edit | devscene:test-fix-plan-writer | 1 | 0.0s | 0.0s |
| Edit | orchestrator | 12 | 0.4s | 0.0s |
| Read | devscene:architecture-reviewer | 23 | 0.7s | 0.2s |
| Read | devscene:branch-reviewer | 22 | 1.0s | 0.5s |
| Read | devscene:layer-implementer | 81 | 2.4s | 0.3s |
| Read | devscene:review-plan-reviewer | 12 | 0.1s | 0.0s |
| Read | devscene:skeptic-reviewer | 2 | 0.2s | 0.2s |
| Read | devscene:statistics-plan-writer | 3 | 0.0s | 0.0s |
| Read | devscene:test-fix-plan-writer | 6 | 0.0s | 0.0s |
| Read | orchestrator | 15 | 7.1s | 5.0s |
| Skill | orchestrator | 1 | 0.0s | 0.0s |
| Write | devscene:branch-reviewer | 4 | 0.2s | 0.0s |
| Write | devscene:layer-implementer | 9 | 0.3s | 0.0s |
| Write | devscene:statistics-plan-writer | 1 | 0.0s | 0.0s |
| Write | devscene:test-fix-plan-writer | 2 | 0.0s | 0.0s |

`Agent` / `Task` rows are sub-agent wall time: each row sums every dispatch's own wall time, which `### Sub-agents` breaks down per dispatch, so dispatches sent together count once each and the sum can exceed the time the orchestrator waited, which is `### Time`'s `Sub-agents (union)`. They are not time spent in a tool.

#### Slowest calls (sub-agent dispatches excluded)

| Tool | Context | Started | Duration | Result bytes | Error | Permission denied |
|---|---|---|---|---|---|---|
| Bash | orchestrator | 2026-12-03T14:55:18.291Z | 6m 10s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T14:49:00.666Z | 6m 10s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T14:17:43.667Z | 6m 08s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T15:13:58.821Z | 6m 07s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T15:20:12.759Z | 6m 04s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T15:07:46.729Z | 6m 04s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T14:30:09.616Z | 6m 04s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T15:01:35.545Z | 6m 03s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T15:26:24.826Z | 6m 03s | 19 | true | false |
| Bash | orchestrator | 2026-12-03T14:23:59.099Z | 6m 03s | 19 | true | false |

#### Polling loops

| Context | Command | Count | Total |
|---|---|---|---|
| devscene:layer-implementer | bash scripts/python-service.sh --package devscene-flow-host lint | 3 | 1.0s |
| devscene:layer-implementer | bash scripts/python-service.sh --package devscene-flow-host test tests/test_boundary.py | 4 | 16.3s |
| devscene:layer-implementer | bash scripts/python-service.sh --package devscene-flow-host test tests/test_layers.py | 4 | 20.9s |
| devscene:layer-implementer | bash scripts/typecheck.sh | 21 | 2m 18s |
| devscene:layer-implementer | git rev-parse --show-toplevel | 15 | 2.4s |
| devscene:layer-implementer | npm test --workspace cli -- test/no-container-home-paths.test.mjs | 3 | 27.0s |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE 2>/dev/null; bash scripts/run-test-suite.sh --wait task_round_1 | 51 | 2h35m |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE 2>/dev/null; bash scripts/run-test-suite.sh --wait task_round_2 | 54 | 2h57m |
| orchestrator | ls harness-runs/STOP harness-runs/PAUSE 2>/dev/null; cat harness-runs/.dispatch_counter | 17 | 3.1s |

### Sub-agents

| Type | Description | Duration | Requests | Output tokens | Input tokens (uncached) | Total input tokens (incl. cache) | Cache read tokens | Cache write tokens | Wall share |
|---|---|---|---|---|---|---|---|---|---|
| devscene:layer-implementer | Implement Task 1 (cli) | 2m 18s | 18 | 7957 | 38 | 956074 | 889357 | 66679 | 0.0147 |
| devscene:layer-implementer | Implement Task 2 (plugin) | 45.2s | 14 | 3807 | 30 | 658372 | 617074 | 41268 | 0.0048 |
| devscene:layer-implementer | Implement Task 3 (flow-host) | 1m 23s | 17 | 8642 | 36 | 864434 | 821124 | 43274 | 0.0088 |
| devscene:layer-implementer | Implement Task 4 (flow-host) | 2m 55s | 29 | 16996 | 60 | 1949539 | 1877462 | 72017 | 0.0187 |
| devscene:layer-implementer | Implement Task 11 (cli) | 5m 26s | 13 | 5057 | 28 | 557761 | 520995 | 36738 | 0.0347 |
| devscene:layer-implementer | Implement Task 5 (flow-host) | 1m 08s | 13 | 7376 | 28 | 668029 | 623555 | 44446 | 0.0073 |
| devscene:layer-implementer | Implement Task 6 (flow-host) | 3m 17s | 26 | 22767 | 54 | 2021211 | 1939496 | 81661 | 0.0209 |
| devscene:layer-implementer | Implement Task 7 (flow-host) | 3m 43s | 36 | 25330 | 74 | 4265357 | 4135190 | 130093 | 0.0237 |
| devscene:layer-implementer | Implement Task 8 (flow-host) | 4m 36s | 31 | 31902 | 64 | 3315768 | 3189127 | 126577 | 0.0294 |
| devscene:layer-implementer | Implement Task 9 (flow-host) | 2m 10s | 23 | 14213 | 48 | 1932805 | 1840415 | 92342 | 0.0138 |
| devscene:layer-implementer | Implement Task 10 (general) | 2m 39s | 39 | 14961 | 80 | 3196249 | 3110676 | 85493 | 0.017 |
| devscene:architecture-reviewer | Architecture review of branch | 1m 30s | 18 | 9408 | 38 | 2383721 | 2203256 | 180427 | 0.0096 |
| devscene:branch-reviewer | End-of-branch code review | 5m 58s | 54 | 38642 | 110 | 11760488 | 11470951 | 289427 | 0.038 |
| devscene:review-plan-reviewer | Meta-review code review | 1m 12s | 12 | 7759 | 26 | 1123197 | 1004598 | 118573 | 0.0077 |
| devscene:layer-implementer | Fix Finding 2 (cli layer) | 58.0s | 10 | 3270 | 22 | 438614 | 384428 | 54164 | 0.0062 |
| devscene:layer-implementer | Fix Finding 2 (general layer) | 27.3s | 6 | 2188 | 14 | 311451 | 271377 | 40060 | 0.0029 |
| devscene:layer-implementer | Fix Finding 1 (flow-host) | 39.7s | 9 | 3256 | 20 | 376220 | 347336 | 28864 | 0.0042 |
| devscene:skeptic-reviewer | Adversarial skeptic review | 3m 35s | 34 | 21808 | 70 | 3288928 | 3156589 | 132269 | 0.0229 |
| devscene:test-fix-plan-writer | Write test fix plan round 1 | 1m 03s | 11 | 7029 | 24 | 685472 | 598298 | 87150 | 0.0068 |
| devscene:architecture-reviewer | Architecture gate on test fix plan | 35.1s | 7 | 3866 | 16 | 610138 | 445286 | 164836 | 0.0037 |
| devscene:layer-implementer | Fix test finding 1 (general) | 38.8s | 8 | 3351 | 18 | 420817 | 368850 | 51949 | 0.0041 |
| devscene:statistics-plan-writer | Write branch statistics | 33.6s | 5 | 4317 | 12 | 202569 | 163605 | 38952 | 0.0036 |

Wall share is each dispatch's own duration over the session's wall, so overlapping dispatches' wall shares can sum past 1.

### Cost and tokens

| Measure | Value |
|---|---|
| Cost | $34.02 |
| Cost — claude-opus-5-5 | $34.02 |
| Input tokens (uncached) | 1218 |
| Total input tokens (incl. cache) | 78489764 |
| Output tokens | 312768 |
| Thinking tokens (main thread) | 3639 |
| Cache read tokens | 76170077 |
| Cache write tokens | 2318469 |
| Cache write tokens, main thread (5m / 1h) | 0 / 311210 |
| Cache hit ratio | 0.9704 |
| Token source | result.modelUsage |

#### Token attribution

| Context | Input tokens (uncached) | Total input tokens (incl. cache) | Output tokens | Cache read tokens | Cache write tokens |
|---|---|---|---|---|---|
| orchestrator | 308 | 36502550 | 4553 | 36191032 | 311210 |
| sub-agents | 910 | 41987214 | 263902 | 39979045 | 2007259 |
| remainder | 0 | 0 | 44313 | 0 | 0 |

Remainder: tokens the session total holds that neither the orchestrator's requests nor the dispatches' transcripts account for.

### Reliability

| Measure | Value |
|---|---|
| API retries | 0 |
| Permission denials | 21 |
| Sub-agents spawned / failed / killed | 22 / 0 / 0 |
| terminal_reason | completed |
| stop_reason | end_turn |
| Turns | 260 |
| Time to first token | 0.9s |
| Rate-limit peak | seven_day 0.24 |
