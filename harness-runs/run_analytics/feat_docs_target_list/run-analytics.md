# Run analytics — feat_docs_target_list

## Whole run

| Measure | Value |
|---|---|
| Sessions | 0 (0 incomplete) |
| Engine / planning node sessions | 0 / 0 |
| Span | — |
| Wall | 6.0s |
| Session wall, summed over sessions | — |
| Active | — |
| Host-suspended | — |
| Idle | — |
| No session open | 6.0s |
| Cost | — |
| Input tokens (uncached) | — |
| Total input tokens (incl. cache) | — |
| Output tokens | — |
| Thinking tokens (main thread) | — |
| Cache read tokens | — |
| Cache write tokens | — |
| Cache write tokens, main thread (5m / 1h) | — / — |
| Cache hit ratio | — |
| Requests | 0 |
| Request latency p50 / p90 / p99 / max | — / — / — / — |
| Requests over the idle threshold | 0 |
| API retries | — |
| Permission denials | — |
| Sub-agents failed / killed | — / — |
| Slowest sub-agent | — |
| Rate-limit peak | — |

Wall runs from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round. Span runs from the first session's start to the last session's end, stopped time included, so Wall can exceed it. Overlapping time counts once. Wall is Active plus Idle plus No session open, the last being the driver's own work, such as gate rounds and function nodes. A session recorded without a work interval counts by its own span. The summed session wall counts each session's wall in full.

## Network refusals

No session was scanned for refusals.

## Possible network attempts in gate logs (best effort)

Lines in finished Run gates logs that carry a proxy refusal string or a plain connect error (`ECONNREFUSED`, `ENETUNREACH`, `EHOSTUNREACH`, `EAI_AGAIN`). They are listed as possible attempts, not refusals. What this list cannot show:

- a test that catches the error and passes leaves no trace;
- a plain connect error cannot be told apart from a host that is unreachable for another reason;
- on macOS, Seatbelt's own violation records go to the system log, not to the test output;
- a test whose name or output quotes one of these strings is listed too.

No Run gates round log was scanned.
