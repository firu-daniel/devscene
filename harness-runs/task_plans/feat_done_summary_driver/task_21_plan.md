### Task 21 — Describe the run-complete row in `docs/watcher.md`

**Goal:** Bring the watcher's operator document in step with the driver. A launch is taken while `D` is open, the driver walks an eleventh row owning `D`, and after a passing gate round no engine session follows unless the docs entry is open.

**Depends on:**
- **Task 3**: `cli/templates/scripts/autonomous-watcher.sh` → `PLANNING_DRIVER_REVIEW_ENTRIES` is `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc D`, mirroring `devscene-flow-host/src/devscene_flow_host/records/ledger.py` → `…, CLARIFICATION_DIGEST_ENTRY` then `RUN_COMPLETE_ENTRY`. Its off reason is `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics, the improvement observations, the clarification digest and the run-complete entry are all done, so none is pending`.
- **Task 14**: `host/phases.py` → `PHASE_TABLES["task"]` ends with `task_run_complete`, owning `D`. It dispatches no agent: it runs the completion check, writes the run summary with `run-summary.sh write`, commits it with `D` ticked, and hands off `done`.
- **Task 20**: `docs/flow-graph-walker.md` gains `### Phase D — the run-complete row`, which this document cites.

**Story-wide facts this task acts on.**
- The watcher's own hand-off code is unchanged. `next: done` already launches no engine session, and `classify_run_exit` reads the finished ledger.
- `run-summary.sh`'s row in the shipped-scripts table is still correct: its caller column names the task engine session. Add *"and the run driver's run-complete step"* there too, since the driver now calls it from the main checkout.

### Targets

- `docs/watcher.md`: **When a launch takes it.**, its off-reason paragraph, **The sequence: the driver, then the engine session, in one launch subshell.**, and the `run-summary.sh` row of the shipped-scripts table.

**Work:**

- [ ] **When a launch takes it.**: add `` `D` `` after `` `Dc` `` in the entry list. Add `RUN_COMPLETE_ENTRY` after `CLARIFICATION_DIGEST_ENTRY` in the mirror list, and *"and its run-complete row, `task_run_complete`"* after the clarification-digest row in the list of rows that own them. In the off-reason paragraph, replace the quoted all-done reason with Task 3's literal, byte for byte.
- [ ] **The sequence…** paragraph:
  - Change *"ten rows"* to *"eleven rows"*, and after *"then its clarification digest, `task_clarification_digest` owning `Dc`,"* add *"then the run-complete step, `task_run_complete` owning `D`,"*.
  - Add that the run-complete row, like the observations and digest rows, dispatches no agent.
  - Add `### Phase D — the run-complete row` to the cited `docs/flow-graph-walker.md` headings.
  - Replace *"After a passing gate round the driver writes the statistics, then the closing observations, then the clarification digest, and the engine session starts at `D`"* with *"After a passing gate round the driver writes the statistics, then the closing observations, then the clarification digest, then runs the completion check and commits the run summary with `D` ticked, and hands off `done`, so no engine session starts"*. Keep the `Dd` sentence that follows, adjusted so it says the engine session starts at `Dd`, before the statistics, the observations, the digest and the run-complete step.
- [ ] The shipped-scripts table's `run-summary.sh` row: in the caller column, *"the task engine session, as its own copy"* becomes *"the task engine session, as its own copy, and the run driver's run-complete step, from the main checkout"*.
- [ ] Before saving, `grep -n "starts at \`D\`" docs/watcher.md` and confirm it prints nothing.

**Verification:**

- `grep -n "PLANNING_DRIVER_OFF_REASON\|are all done, so none is pending" docs/watcher.md` shows the new reason, and `grep -c "task_run_complete" docs/watcher.md` is at least 2.
- The quoted off reason in `docs/watcher.md` equals the `PLANNING_DRIVER_OFF_REASON` value in `cli/templates/scripts/autonomous-watcher.sh` character for character.

**Deviations from plan:**
- **Assumption:** the off-reason paragraph's lead-in, *"A ledger whose … clarification digest entries are all done"*, also gained the run-complete entry (*"clarification digest and run-complete entries"*), so the sentence's condition matches the quoted reason it introduces; reversible by reverting that phrase.
- The sequence paragraph's *"neither has a session of its own"* became *"none has a session of its own"*, since three rows now share the clause.
