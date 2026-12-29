### Task 15 — Run the tests between the reviews and the gates

**Goal:** The engine runs the new row after the last review and goes on to the gates in the same drive once `E` is ticked. After a failed round it hands the run to the session at `E`.

**Depends on:** Task 13: `run_interactive_tests_row(request, *, call_ends) -> RowOutcome` answers `handed_off` both when `E` is ticked and when a failed round's findings wait for their fixes; it raises `AgentsNeeded`, `WaitNeeded` or `PromptEdited`. Task 14: `INTERACTIVE_TESTS_PHASE` in the task engine's table. Task 3: `read_test_round(...).fixing` is the merged index whose fixes are open.

**Where this task stops.** What the command prints is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] The row's runner in `_ROW_RUNNERS`, handed `call_ends`, and its resolved check: `_function_row_resolved` over `E` with a saved `Call` counting as open, since the tick is on disk before its commit and its push follow.
- [ ] A mark at `E` the user set and committed, `[-]` or `[x]`, resolves the row whatever walk is saved, but for a walk at `tick` or `tick_push`. The question after a third failed round offers that way out.
- [ ] A row that ended `handed_off` with `E` still open hands the run over with `next_entry` `E` instead of raising the fault for an entry left open twice. That holds for this row alone, only with a `terminal`, and only while `fixing` names an index. `require_screened_prompt` runs before the hand-over, as before any other.
- [ ] A headless drive never runs the row: its setup row has marked `E` skipped. With `E` open in a headless drive's table the engine keeps today's fault, worded for an entry no row of a headless drive runs. On a `park`, the answered pairs this flow raised and did not use are in `held`.
- [ ] The module docstring says all of this and no longer calls the interactive tests the session's in a task run. In `test_engine_run.py` the cases that hand over at `E` with nothing tested now run over a stand-in for the row; new cases cover the goal's two ends and each rule above.

**Verification:**

- With `E` at `[-]` or `[x]` a typed call goes from the last review's fix to the gates, as today.
- A `user_review` drive still hands over at `R4`, with no change to its cases.
- No headless case changes, but for the narration line a resolved row prints, `phase task_interactive_tests: resolved`.

**Deviations from plan:**

- **Assumption:** the engine reads the mark of `E` from the ledger on disk and does not check that `HEAD` holds it, because only `tick` lets the run set it, and a fresh drive's setup row commits the ledger as it is on disk. Reversible: one condition in `_tests_marked_by_hand`.
- **Assumption:** "today's fault" for an open `E` in a headless drive is `UNOWNED_OPEN_ENTRY` with its text unchanged. Reversible: one message.
- A headless drive passes over a marked `E` with a walk saved at `tick` or `tick_push` too, since it never runs the row. The plan states the exception for those two nodes without naming the route.
- Evidence downgrade: "No headless case changes" is proven by `test_engine_run.py` alone. The `test_run_driver_*.py` suites, which Task 14 left failing for want of this task's runner, were not run, since this task does not edit them: deferred to the Run gates phase.
