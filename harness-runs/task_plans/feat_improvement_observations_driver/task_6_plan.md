### Task 6 — State the driver's observations step in the core, the flow document and the ledger document

**Goal:** Correct the three shared documents that say where the driver stops in Phase D and what a missing observations file means.

**Depends on:**

- Task 1, the graph `<scripts_dir>/flows/task_improvement_observations.graph.json`.
- Task 4, whose section `## The script-driven path — what the run driver writes` in `plugin/instructions/improvement_observations_instructions.md` owns the driver's behaviour. These documents point to it.

**The hand-off after this branch.** Once `G` and `Dd` are resolved, the driver writes the statistics (`Ds`), then the closing observations (`Do`), and the engine session enters at `Dc`. With `Dd` open the driver still hands off at `Dd`, before the statistics; the engine session then runs each later step whose entry is open.

**Where this task stops.** D.1, D.2 and their bullets are not edited: the Done summary is out of this branch's scope.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **The core, `## Phase D — Done`.** After the statistics sentences of the script-driven paragraph, add that the driver then walks the observations graph, dispatching no agent, and that a failed write or commit is logged and `Do` still ticked. The **`Dd` resolved** bullet now ends at `Dc`.
- [ ] **The flow document, the *"Routing of the planning loop"* row.** Add the observations graph after the statistics graph, its file committed with `Do` ticked.
- [ ] **The flow document, `## Improvement observations`.** In **Per-branch intake, human triage.**, the driver keeps the file from the start of the run to its end and commits it when each drive ends. In **Best-effort, never a gate.**, an absent file means "nothing observed" only on a run the driver did not drive; on a driver run the file always exists, and one with no entry means nothing was observed.
- [ ] **The ledger document, §1.5.** The sentence that the run driver owns `Ds` on the script-driven path now names `Ds` and `Do`.

**Verification:**

- `git grep -n -e "session enters at .Do" -- plugin` prints nothing.
- `### D.1 Write the first branch-statistics file (pre-user-review)` still holds exactly one fenced block, and its heading is byte-identical: the run driver cuts its prompt from there.
- `### 1.3 Templates` in the ledger document is unchanged.
