### Task 17 — Document the driven update in the developer documents

**Goal:** Record the decisions behind the driven UI-test plan update, and correct every developer document that says where a round's engine session takes over.

**Depends on:** Tasks 1 to 16. Check each statement against the code they landed.

The decisions to record, each with its reason:

- **`RU` rides on the plan's commit only when the plan changed**, and otherwise has a commit of its own. The Done summary reads a `chore: Add UI-test plan` commit as an update.
- **A record beside the walk says that an update is unfinished and what its writer left.** The graph-change gate discards walks, and a job's state bundle keeps the tracked index but adds new per-test files, so a resumed commit could otherwise land a mixed plan or tick `RU` over a lost one.
- **An unfinished update is done again from `HEAD`.** Cost: while one is unfinished, a person's uncommitted edit of the plan is dropped with it, and the question says to commit such an edit first.
- **A tick that is on disk alone is undone before the graph-change gate**, for `RU` as for `R3`, because the gate and the setup row commit the ledger as it is on disk.
- **The writer gets every answer of its round until the update lands**, because each run starts from the committed plan.
- **A park names its round**, because one clarification folder serves them all.
- **The writer is exempt from the time check only when the drive has run nothing before it.** It is its row's first agent, which would otherwise always start.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: after `### A user-review round's fixes`, add `### A user-review round's UI-test plan update`, dated and naming this branch, with the decisions above. Say what it supersedes in the section before it: the hand-off at `RU`. Close with **Not yet run.**: what a real run must still show, and which suites hold the behaviour with the agents stubbed. The older record stays as written.
- [ ] `watcher.md`: the shipped-files table names the new graph. The script-driven planning section adds the update to what the driver does in a round, what it parks on, the new hand-off at `RG`, the new launch text and the new wording of the overload message, and names the two new suites.
- [ ] `remote-execution.md`: the driver also updates the UI-test plan, stops before an update that does not fit the job's remaining time, and the next job goes on there. **The walker state.** names the walk's folder `user_review_ui_test_plan/` and the record's, `open_ui_test_update/`.
- [ ] `instruction-files.md` → `### The fixes loop`: with the setting on, the driver runs QA.0, sends QA.0's fenced block as the writer's prompt, and commits by Override L's subjects. A change to that block, its heading or the Done summary's rule is therefore also an edit to both copies of the graph or to `host/ui_test_plan_step.py`.

**Verification:**

- Re-run the story index's derivation entries A and C. Every file they print is a row of the register, and none still says that a driven round's engine session updates the UI-test plan, except inside a dated record that a later one supersedes.
- The new section gives no measured time and no count of tests.

- **Deviations from plan:** Beyond the hand-off at `RU`, the new `flow-graph-walker.md` section also records that it supersedes, in `### The boundary time check and the per-entry loop`, the first-stopping-point exemption for this row, as the fixes record does for its own row: the writer's exemption decision overrides that bullet. In `watcher.md` → **When a launch takes it.**, a round's required plugin files now also name `instructions/user_review_fixes_instructions_core.md`, which Task 14 added to `planning_driver_ready`; the plan did not list that paragraph, and leaving it would have misstated when a launch takes the driver. Step 1 of the round sequence and **Where it runs, by execution mode.** were updated for the same reason.
