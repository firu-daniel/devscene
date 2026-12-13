### 2. Say how the digest prints a time figure that is null

**Grade:** Should Fix

**Site:** `plugin/commands/branch-status.md` → step 4, **Run analytics (focused single-branch view only; read-only).**, the `Time:` line, the sentence "Leave out ` · no session open <h>h<mm>m` when `no_session_ms` is absent or `null`."

**Problem.** This branch lets a record exist with work intervals and no session: `run-analytics.sh` writes one when a launch ended before any session opened. Its `.run` has numbers in `wall_ms` and `no_session_ms`, but `active_ms`, `host_suspended_ms` and `idle_ms` are `null`.

The `Time:` line gives a format for those three figures and a rule for a null `no_session_ms` only. For this record the agent has no instruction for the other three, so it may print `0h00m`, which would report a measurement that was never made. The Markdown report prints `—` for the same values, and the task requires the digest and the report to agree.

**Why it is reachable.** In `cli/templates/scripts/flows/task_setup.graph.json`, the `unsafe` outcome of `screen_plan` goes to `screen_park`, and the `missing` outcome of `check_task_prompt` parks. Both are function nodes, so a first launch that parks there has dispatched no session. The watcher still records the launch and commits the document, and a parked run is when an operator runs `/devscene:branch-status`.

**Proof.** `bash scripts/scratch-run.sh harness-runs/scratch/skeptic_probe_2.mjs` rolled up and rendered a document with one two-minute interval and an empty `sessions` array:

```
{"wall_ms":120000,"active_ms":null,"host_suspended_ms":null,"idle_ms":null,"no_session_ms":120000,"sessions":0,"node_sessions":0,"span_ms":null}
| Wall | 2m 00s |
| Active | — |
| Host-suspended | — |
| Idle | — |
| No session open | 2m 00s |
```

The path through the setup graph and the watcher was confirmed by reading the graph, `spawn_engine` and `record_run_analytics`, not by running a launch. The digest's output was not produced either, because it is written by an agent following this text.

It is a Should Fix because the gap leaves the output undefined; no instruction names a wrong value.

**Fix.** In the `Time:` item, directly after the sentence quoted under **Site**, add:

```
Print `—` in place of any other time figure that is `null`, as `run-analytics.md` does: a record that holds no session has no active, host-suspended or idle figure.
```

Change no other line of the file.
