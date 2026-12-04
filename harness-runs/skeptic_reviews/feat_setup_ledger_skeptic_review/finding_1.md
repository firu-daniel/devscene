### 1. A ledger the driver wrote with `P0` `[ ]` is never closed on the engine-session path, so the finished run can never be classified `completed`

**File:** `plugin/instructions/task_plan_writing_instructions_autonomous.md` (`## Override 5 — pause/resume + flow-progress ledger (planning half)`, the `P0` bullet): "on a launch that found the ledger already present and whose screen handed pairs not yet recorded"; and `plugin/instructions/autonomous_pause_and_ledger.md` (`### 1.4 Creation` → **The screen entry.**, the **A later launch** bullet): "On a ledger with no `P0` / `R0` line, that flip first inserts the entry `[x]`"
**Class:** Wrong behaviour
**Failure:** Take a run whose driver-written ledger carries `P0` `[ ]`, and suppose the watcher relaunches it with the driver off: `execution.scriptDrivenPlanning` turned to `false`, or `planning_driver_ready` refusing on an unprovisioned flow host or an unresolvable plugin root. Then the engine session finishes every other entry and leaves `P0` `[ ]`, and `classify_run_exit` records the run `paused` / `unfinished` on every exit, never `completed`.

**What changed.** Before this branch, the only writers of the task ledger laid `P0` down `[x]`: the engine session's planner fork and the setup session's step 4a. This branch adds a third writer, `host/ledger_creation.py` → `render_ledger`, reached through `write_ledger`. It commits the ledger with `P0` `[ ]` **before** the screen runs. Only the setup graph's `mark_screened` node, after `commit_rescreened`, turns it `[x]`. The branch's own §1.4 text says so: *"Under the run driver, the ledger is already committed with `P0` `[ ]` when its screen parks."* The same holds when the setup row stops, pauses, goes undelivered or parks on any node between `commit_ledger` and `mark_screened`.

**Why it is reachable.** A later launch of that run is not guaranteed to go through the driver. `autonomous-watcher.sh` → `spawn_engine` runs `engine_pipeline "$launch_prompt"`, the engine session alone, whenever `planning_driver` is not `1`. That happens when the key is `false` or not a boolean, or when `planning_driver_ready` refuses because the flow host cannot run `devscene-run-driver`, the runtime root does not resolve, or its `plugin.json` is unreadable. `cli/test/watcher-planning-driver.test.mjs` exercises each of these as "one engine session, and the off line". On that path, nothing in the engine session flips an existing `P0` `[ ]`:
- The planner fork's `P0` bullet fires only when the screen *"handed pairs not yet recorded"*. It inserts `P0` `[x]` only *"where the ledger has none"*.
- §1.4's **A later launch** bullet is the same: it appends lines and inserts the entry only on a ledger with no `P0` line.
- §1.5 adds that `P0` *"never goes back to `[ ]`"*. No rule anywhere moves it forward from `[ ]`.

The driver's screen may already have recorded every pair before it stopped, or the engine session's screen may hand pairs that it appends under the `[ ]` line, keeping that mark (as `append_screened_line` does). Either way `P0` stays `[ ]`.

**The observable result.** `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_ledger_phases` puts `P0` into the planning set whenever the ledger carries its line (`optional="P0"`, `p1="$optional $p1"`). A `[ ]` there makes planning `pending`. `hr_run_ledger_state` then answers `unfinished` unless all four phases read `done`. `classify_run_exit` turns that answer into `status paused pause_reason unfinished` and a `paused` notification on a zero exit, never `completed`. The bounded auto-resume relaunches the engine session, which again leaves `P0` alone, until the allowance runs out.

**Proof (probe, executed).** `bash scripts/scratch-run.sh harness-runs/scratch/skeptic_p0_open.py` sourced `cli/templates/scripts/lib/harness-run-lib.sh` and ran `hr_ledger_phases` on two task ledgers. Both had every entry from `P1` to `D` `[x]`, and they differed only in `P0`:

```
'- [ ]' -> task - pending done done done 0
'- [x]' -> task - done done done done 0
```

That `pending` is the planning phase `hr_run_ledger_state` reads as `unfinished`. The `classify_run_exit` mapping from `unfinished` to `paused` was confirmed by reading `autonomous-watcher.sh` → `classify_run_exit` (the `ledger_state = unfinished` arm); it was not executed.

**Fix.** Make the engine session's planner close a `P0` `[ ]` once its own screen has passed. Two plugin edits, nothing else:

1. In `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 5 — pause/resume + flow-progress ledger (planning half)`, replace the `P0` bullet

   ```
   - `P0` — on a launch that found the ledger already present and whose screen handed pairs not yet recorded: append their record lines under `P0`, inserting `P0` `[x]` as the first `## Planning` line where the ledger has none, and commit them with the §1.6 call, `--entry P0`, before the first `task-plan-writer` dispatch. `P0` is never `[-]` and never reverts.
   ```

   with

   ```
   - `P0` — on a launch that found the ledger already present and whose screen passed: append the record lines of any pairs it handed that are not yet recorded under `P0`, insert `P0` `[x]` as the first `## Planning` line where the ledger has none, and flip a `P0` found `[ ]` to `[x]` (a ledger the run driver's setup graph created before its screen finished). When that edit changed the file, commit it with the §1.6 call, `--entry P0`, before the first `task-plan-writer` dispatch. `P0` is never `[-]` and never reverts.
   ```

2. In `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.4 Creation` → **The screen entry.**, in the **A later launch** bullet, insert this sentence after *"that flip first inserts the entry `[x]` as the first line of its section."*:

   ```
   A task-engine launch whose screen passed and that finds `P0` `[ ]` (left so by the run driver's setup graph, whose screen stopped before its `mark_screened` node) flips it to `[x]` in that same edit, whether or not it appends a line.
   ```

Keep every cited heading byte-identical. `### 1.4 Creation` and `## Override 5 — pause/resume + flow-progress ledger (planning half)` are cited elsewhere. Change no code: the driver's own path already flips `P0` through `mark_screened`. No test is added, because this is a `plugin` prose change. After the edit, run the `plugin` layer's grep for the changed wire, `grep -rn 'P0' plugin/instructions/`, and confirm that no other P0 bullet still says an existing `[ ]` entry keeps its mark.
