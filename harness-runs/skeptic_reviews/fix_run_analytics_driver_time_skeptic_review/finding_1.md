### 1. Explain in the report why Wall can exceed Span

**Grade:** Should Fix

**Site:** `cli/templates/scripts/lib/run-analytics-report.jq` → `whole_run`, the explanation string opening "Wall runs from the run's start to its completion"; and `cli/test/run-analytics-report-work-time.test.mjs` → the case `two 30-minute parks are left out of the wall time`.

**Problem.** The `## Whole run` table prints `Span` directly above `Wall`. `span_ms` is still `last_at - first_at` over the sessions alone, while `wall_ms` now also counts the driver's work before the first session, between sessions and after the last one. Before this branch, Wall was the union or the sum of the sessions' spans, so for sessions with timestamps it never exceeded Span. Now it can, and in a driver run without parks it usually will, because setup function nodes run before the first session and gate rounds or commits can follow the last one.

The explanation under the table says that Wall "runs from the run's start to its completion", and nothing there says what Span measures. An operator who reads Span as the run's whole elapsed time, and takes Span less Wall as the time the run was stopped, gets a negative number.

**Proof.** `bash scripts/scratch-run.sh harness-runs/scratch/skeptic_probe.mjs` rendered a document with one work interval 10:00–11:18 and two sessions covering 10:05–10:30:

```
| Span | 25m 00s |
| Wall | 1h18m |
| Active | 25m 00s |
| Idle | 0.0s |
| No session open | 53m 00s |
```

It is a Should Fix because both figures match the program's header and no step fails. Only the report's explanation is incomplete.

**Fix.** Two edits. Change no figure.

1. In `whole_run`'s explanation string, insert this sentence directly after "…and the time between a completed run and a later fix round.":

```
Span runs from the first session's start to the last session's end, stopped time included, so Wall can exceed it.
```

2. In the test case `two 30-minute parks are left out of the wall time`, whose `PARKS` document has one session 10:00–10:30 and a wall of 2h, add after the existing `| Wall | 2h00m |` assertion:

```js
  assert.match(markdown(PARKS), /^\| Span \| 30m 00s \|$/m);
  assert.match(markdown(PARKS), /so Wall can exceed it/);
```

Leave this repository's rendered copy, `scripts/lib/run-analytics-report.jq`, as it is: the story index states that the maintainer re-renders it after the merge.
