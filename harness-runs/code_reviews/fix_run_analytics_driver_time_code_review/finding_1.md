### 1. Add the work-intervals file to the watcher document's output table

**Grade:** Should Fix

**File:** `docs/watcher.md` → `## 3. The daemon`, the table under "**Where its output goes.** All of it is under `<state_dir>/autonomous_logs/` in the main checkout:"; and the same file's `run-analytics.sh` row in the script table, "Records each headless session's time, cost, reliability and network refusals from the teed stream".

**Problem.** The watcher now writes one more file per run, `<branch>.work-intervals.jsonl` (`cli/templates/scripts/autonomous-watcher.sh` → `record_work_event`). The table introduces itself as all of the watcher's output in that directory, and its last two rows are the per-run files `<branch>.log` and `<branch>.stream.jsonl`. The new file has no row, so the list is incomplete.

The `run-analytics.sh` row has the same gap. It lists what the script records and from which sources, and it does not name the work intervals the script now copies into the record.

The branch updated `### Run analytics` in this document and the shipped `cli/templates/state-dir/autonomous_logs/README.md`, but not these two places.

It is a Should Fix because both places only describe the tool, and no step in them fails.

**Fix.** Two edits, both in `docs/watcher.md`.

1. Add this row to the output table, directly after the `<branch>.stream.jsonl` row:

```markdown
| `<branch>.work-intervals.jsonl` | when that run was working: one `start` and one `stop` line per launch, each with its UTC time — what the run analytics measure the run's wall time from (§2, *Run analytics*) |
```

2. In the `run-analytics.sh` row, replace

```
and the possible network attempts its scan finds in each finished round's log there, into `<state_dir>/run_analytics/<branch>/`
```

with

```
the possible network attempts its scan finds in each finished round's log there, and the run's work intervals from `<branch>.work-intervals.jsonl`, into `<state_dir>/run_analytics/<branch>/`
```

Change no other cell of either table.
