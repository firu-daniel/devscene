### Task 18 — Document the driven Run gates of a round in the developer documents

**Goal:** Record the decisions behind a round's Run gates on the run driver, and correct every developer document that says where a round's engine session takes over.

**Depends on:** Tasks 1 to 17. Check each statement against the code they landed.

The decisions to record, each with its reason:

- **The driver goes as far as the test fixes** (task prompt, Decided). On open fixes it hands off at `RG`, and the engine session makes them with per-unit review on, as the fixes fork binds it. Making them on the driver is a later branch.
- **A round's gate key is `review_<n>`**, so its gate lanes, test fix plans, plan reviews and walk never meet a task run's or another round's, and a later round starts at gate round 1.
- **Every park opens with the round's line and is read back by round**, because one clarification folder serves every round and the task run, and a park matched by its raiser alone would hold a later round.
- **The task run's functions, prompts and park texts are reused, keyed by gate key and entry**, with the task run's values as defaults. The not-fixable park names `RG` for a round, so it offers only routes the round can carry out.
- **While `RG` is open in `HEAD`, the round's test fix plan paths do not park the working-tree check, and an `RG` tick on disk alone is undone before the graph-change gate.** Cost: a person's uncommitted edit of that plan does not park the launch either.
- **The row's first stopping point is exempt from the time check only when the drive has run nothing before it**; the gates stay exempt, as the task run's.
- **A launcher answer of `in-session` hands the round's Run gates to the engine session at `RG`**, as a task run's hands off at `G`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: after `### A user-review round's UI-test plan update`, add `### A user-review round's Run gates`, dated and naming this branch, with the decisions above. Say what it supersedes in the section before it: the hand-off at `RG`. Close with **Not yet run.**: what a real run must still show, and which suites hold the behaviour with the agents stubbed. The older record stays as written.
- [ ] `watcher.md`: the shipped-files table names the new graph. `### Script-driven planning (opt-in pilot)` adds the round's Run gates to what the driver does in a round, what it parks on, the hand-offs at `R5` and at `RG`, the new hand-off text, the new wording of the overload message, the round's added plugin file in **When a launch takes it.**, and names the two new suites.
- [ ] `remote-execution.md` → `### Script-driven planning`: the driver also runs a round's Run gates up to its test fixes, stops before a step that does not fit the job's remaining time, and the next job goes on there. Say whether a new job reuses a finished gate verdict: read `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_planning_paths` and the `.gitignore` entry for `test_run_logs/` and state what they show. **The walker state.** names the walk's folder `user_review_run_gates/`.
- [ ] `instruction-files.md` → `### The fixes loop`: with the setting on, the driver runs the round's Phase G up to G.3, sends the G.2 blocks of `plugin/instructions/plan_orchestration_instructions_core.md` as the prompts, and keys them by the fixes core's `<gate_key>`. A change to those blocks, their headings, the `fixable: 0` routes or that `<gate_key>` row is therefore also an edit to the graph's two copies or to `host/run_gates.py`, `host/gates_dispatch.py` or `host/gates_parks.py`.

**Verification:**

- Re-run the story index's derivation entries A, B and C. Every file they print is a row of the register, and none still says that a driven round's engine session runs the round's whole Run gates, except inside a dated record a later one supersedes.
- The new section gives no measured time and no count of tests.
