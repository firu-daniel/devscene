### Task 8 — Run one drive of the fix-planning row

**Goal:** Compose the pieces into `run_fix_planning_row`, one drive of a round's fix planning from its opening checks to its stop, reporting which answers it used.

**Depends on:**

- Task 3: `parse_applied_answers`, `read_fix_plan_pairs(repo_root, state_dir, branch, index)`.
- Task 4: `FixPlanFunctions`.
- Task 5: `bind_review_round(graph, number)`, `decide_fix_plan_entry(walker, repo_root, state_dir, branch)`.
- Task 6: `FixPlanPromptBuilder`, `FixPlanExecutor`.
- Task 7: `FixPlanOutcome` and the module's acting function, which returns the stop kind.

**Where this task stops.** The row runs when called. Registering it with the engine, and everything before it in a launch, is Task 10's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/drive_start.py`
- `devscene-flow-host/tests/test_fix_plan_run.py` (new), `tests/test_drive_start.py`

**Work:**

- [ ] `drive_start.py`: split the publish out of `prepare_drive` as `publish_landed(push_script, worktree, narrate, observations)`, which `prepare_drive` calls. Its narration, its observation and its errors stay as they are.
- [ ] `FixPlanBoundary`, the row's `BoundaryRule`: a set of calls is never a stopping point, so a pause or a time stop always falls before an agent is sent and after the last commit. A set of dispatches is one, and needs `set_seconds` for it plus three times `CALL_SECONDS`, the calls that follow. `FileRunSignals` already lets a row's first set go out whatever the time left, so a chained job always moves on.
- [ ] `run_fix_planning_row(request: RowRequest) -> RowOutcome`, over `single_row.py`'s two types. In order: the kill switch and STOP; the active round, through `active_review_round`, its absence a `RecordError`; the bound graph and its walker; the dispatch counter's reset; `publish_landed`, then `Observations.note_restore(None)`; the entry decision; the run through `start_run` or `continue_run`; the act on its exit. Run no restore: it would remove a person's untracked files, which a round does not do today. Build the sessions, the limits, the kill-switch-aware signals and `ClaudeExecutor` as `planning_run.py` and `single_row.py` do, importing what they share.
- [ ] `consumed` is, ascending and only when a walk ran or an applied pair was found: each answered pair of this fix plan raised by a function node, and each pair whose number the answers record in `HEAD` lists. A pair handed to a writer that asked again, failed, or was killed before its draft was committed is not consumed, so it stays for the next launch. A pair the record already lists is consumed and never sent again.
- [ ] Fill `FixPlanOutcome.writer_counts` from the writer's last `returned` document of this drive, and `pending` from the walker after a halt.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_run.py` and `… tests/test_drive_start.py` pass, the existing `test_drive_start.py` cases unedited.
- With fake agents and the fake wrapper: a first-round pass; a fail, a revision and a pass; a PAUSE placed while the writer is out, which stops before the gates with the draft committed; a deadline that the gates do not fit, which is `budget`; three undelivered writer runs.
- `consumed` is asserted for an answer that led to a draft, for one that led to more questions, and for one already in the committed record.
- The boundary is asserted to give no seconds for every set of calls.

**Deviations from plan:**

- `host/fix_plan_entry.py`, outside the Targets, changes too: its private `_applied_answers` is now `applied_answers`, so the row reads the answers record in `HEAD` through the one reader instead of a copy.
- **Assumption:** a launch that finds the kill switch or STOP reports `consumed` `()`, even when the record lists an answered pair, since it reads nothing before it stops. Reversible: the pair stays in place and the next launch reports it.
