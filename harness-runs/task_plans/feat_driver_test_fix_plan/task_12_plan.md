### Task 12 — Correct `docs/watcher.md`'s sentence that the Run gates row has no dispatch node

**Goal:** `docs/watcher.md` says the driver runs *"one headless session per dispatch node; the Run gates row has none"*. That is false once the row dispatches `test-fix-plan-writer` and `architecture-reviewer`. Correct the sentence and keep the rest of the paragraph.

**Depends on:** Task 7, after which `host/run_gates_run.py` → `run_gates_row` runs one headless session per dispatch node of `task_run_gates`, the nodes `write` and `revise` (`test-fix-plan-writer`) and `arch` (`architecture-reviewer`). Task 11, which records the same change as a dated decision in `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`. This sentence points there; it does not restate the decision.

**How this task's implementer reads the conventions.** This is a catch-all `general` task: read every configured layer's conventions document. The paragraph is the watcher's own account of the driver-then-engine sequence. Only the clause this branch falsifies changes (story index `## Scope register` row 9).

### Targets

- `docs/watcher.md` — **The sequence: the driver, then the engine session, in one launch subshell.**

**Work:**

- [ ] Replace *"with one headless session per dispatch node; the Run gates row has none"* with wording that the driver runs one headless session per dispatch node of every row, the Run gates row's being its test fix plan writer and its architecture gate. Add `### Phase G — the Run gates row` to the paragraph's existing citation list only if it is not already cited there.
- [ ] Keep, unchanged, the sentences on where the engine session starts (*"at `D` after a passing gate round, and at `G` after any other"*, still true for the `fix` arm, `in-session` and the round cap) and on how a driver-raised park relaunches the driver (`planning_driver_answered_park`, which already covers the new `task_run_gates <node>` parks).

**Verification:**

- Re-run the story index's `## Scope register` command entry: its `Run gates row has none` term no longer matches `docs/watcher.md`.
- The paragraph's other citations still resolve.
