# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_1_plan.md` — the `deadline` reason never reaches the bundle, and the chained job announces itself**
   Task 1 changes only `cli/templates/scripts/autonomous-watcher.sh` and two suites. Two code paths it does not touch defeat the behaviour it plans:
   - `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_status_write` writes the job's `remote_status.json`. It accepts only `usage|budget|user|overload|unfinished` as `pause_reason` and writes any other value as empty (header: *"A `pause_reason` outside the bundle's vocabulary is written empty."*). The self-adopted copy, `scripts/lib/harness-run-lib.sh`, has the same list. So `classify_run_exit` records `deadline` in the registry, but the bundle's `status.json` carries `pause_reason: ""`.
   - `autonomous-watcher.sh` → `run_job`, the `pause)` resume arm, reads `prev_reason` from that bundle status and checks `if [ "$prev_reason" != "budget" ]; then notify resumed …`. A chained job after a `deadline` stop therefore sends a `resumed` notification. That breaks the story index's *"Job mode answers `deadline` … exactly as it answers `budget`"*, and the task prompt's *"chains a new job on it the way it does after a self-pause"*, whose continuation is silent.
   Task 17 also re-copies only `autonomous-watcher.sh` and `remote-run.sh` into `scripts/`, so it would not carry a library change across either.
   **Raised against:** "The job ends `job: paused continue`; the written `remote_status.json` carries `pause_reason: deadline` and decision `continue`"
   **Must hold:** Every place that stores or reads a pause reason on the job path treats `deadline` as `budget` is treated: `hr_remote_status_write`'s vocabulary, and the chained job's resume-notification gate. Some task targets each of them, and the self-adopted library copy is brought back to byte equality.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 1 as written, then the job-mode case's `remote_status.json` holds `pause_reason: ""` and its assertion of `deadline` fails. If the case is loosened to pass instead, the chained job sends a `resumed` notification on every budget continuation.
   **Fix:** In `task_1_plan.md`, add `cli/templates/scripts/lib/harness-run-lib.sh` to `### Targets`. Add `deadline` to `hr_remote_status_write`'s accepted `pause_reason` list and to its header. Widen `run_job`'s `pause)` arm guard so that neither `budget` nor `deadline` sends `resumed`. Add a job-mode case: a `--resume pause` job whose `remote_status.json` holds `pause_reason: deadline` sends no `resumed` notification. In `task_17_plan.md`, add `scripts/lib/harness-run-lib.sh` to the byte-for-byte re-copy and its `cmp` check.

2. **`task_12_plan.md` — the canonical loop graph cannot load as specified, and `iteration` leaks across units**
   The format-6 schema (`graphscene/src/graphscene/schemas/flow-graph.schema.json` → `ordinaryEdge`) allows `reset` to name **one** counter (`"$ref": "#/definitions/identifier"`). It also makes `increment` and `onCap` require each other (`"dependencies": { "increment": ["onCap"], "onCap": ["increment"] }`). Task 12 plans:
   - `pick`'s `next` → `implement` "with `reset` of `layer` and `iteration`": two counters on one edge, which the schema cannot express;
   - `advance`'s `more_layers` → `implement` "with `increment` `layer`", while declaring `layer` "cap 20, no `onCap`, so inert": an `increment` with no `onCap` fails the schema stage of `load_graph`.

   If only one of the two counters is reset at `pick`, the other carries over into the next unit. When `iteration` is the one carried over, a unit whose last layer went FAIL → PASS leaves `iteration` above 0 into the next unit's first `implement`. Task 11's `LoopPromptBuilder` then picks `fix.md` with no recorded findings file, which is its stated `ValueError`.
   **Raised against:** "**`pick`** (`pick_entry`): `next` → `implement` with `reset` of `layer` and `iteration`"
   **Must hold:** Every edge in the canonical graph is schema-valid: at most one `reset` per edge, and an `onCap` on every incrementing edge. Both `layer` and `iteration` are 0 at the first `implement` of every unit.
   **Class:** Wrong build
   **Failure:** If the implementer writes `entry_loop_document` as Task 12 specifies, then `entry_loop_graph(…)` raises a schema-stage `GraphError` on the `more_layers` edge. Its "all four variants load" case fails, and so does every run-mode case in Tasks 12–14 that loads the graph.
   **Fix:** In `task_12_plan.md`, give the `more_layers` edge an `onCap` (for example `<escalate>`, reason `cap`) and drop "no `onCap`, so inert". Reset each counter on its own edge. For example, `pick`'s `next` resets `layer`; `review`'s `PASS` → `advance` and `implement`'s non-review routes into `advance` reset `iteration`, as `task_plan_writing.graph.json` resets `iteration` on its `PASS` edge. Add a run-mode case: a review FAIL → PASS on a unit's last layer is followed by an iteration-0 `implement` for the next unit.

## Should Fix
- **`task_5_plan.md`** — `devscene-flow-host/tests/test_run_control.py` already calls `signals.pause_requested()` with no argument in five places. The Work bullet adds new cases but never says to give those existing calls a `pending` argument. They fail under the new signature until the implementer notices.
- **`task_14_plan.md`** — "Reuse `host/planning_run.py` → `graph_contracts` and `planning_limits()`": `planning_limits` is defined in `host/run_control.py`. `planning_run.py` only imports it.
- **`task_11_plan.md`** — "Only the first such clause per unit is kept, with `dispositioned` before `already passing`" can be read as first-come. `plugin/instructions/unit_loop_core.md` → step 6 says a `dispositioned` clause wins whenever any layer was dispositioned, even when an earlier layer was already passing. State the precedence explicitly, and add a case with an already-passing layer 0 and a prohibited layer 1.

## Nice to Have
- **`task_15_plan.md`** — the kill-switch arm names its narration and observation but not its returned `StopKind` (presumably `"kill_switch"`). Every other arm states its return.
- **`task_10_plan.md`** — `UnitNotes.drain()` puts the flags and the disposition clause in insertion order. A later layer's flag can then land after an earlier layer's `dispositioned:` clause, while step 6 lists the flags before the clause.
