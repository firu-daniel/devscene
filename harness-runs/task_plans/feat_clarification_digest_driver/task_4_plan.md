### Task 4 — State the driver's digest step in the fork, the core, the ledger document and the flow document

**Goal:** Make an engine session that finds `Dc` resolved skip the digest, and correct the shared documents that say the driver stops at the digest.

**Depends on:**

- Task 1, the graph `<scripts_dir>/flows/task_clarification_digest.graph.json`.
- Task 3, whose section `## The script-driven path — what the run driver writes` in `plugin/instructions/clarification_digest_instructions.md` owns the rule. These documents point there and restate none of it.

**The hand-off after this branch.** The task engine's Phase D entries are, in order, `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest and `D` completion check. Once `G` and `Dd` are resolved, the driver runs the steps of `Ds`, `Do` and `Dc`, and the engine session enters at `D`. With `Dd` open the driver still hands off at `Dd`, and the engine session then runs each later step whose entry is open.

**What the driver does at the digest step, as background.** It walks the digest graph and dispatches no agent. It writes the digest, then commits and pushes it with `Dc` ticked. A branch that never parked, or a failed write or commit, has `Dc` ticked alone. The flow document records this. The core does not, because none of it changes what the engine session does.

**Where this task stops.** `### D.1`, `### D.2` and the Done-summary bullets are not edited. Neither is `user_review_fixes_instructions_autonomous.md`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **The fork, Override J.** Open with the condition Override I opens with: skip this override whole when `Dc` is already resolved, as it is after the run driver ran the step, and go on to the D.2 steps. Point to the module's new section. In **Ledger / resume**, `Dc` belongs to whichever runs the step, the run driver or this session; the flip rules stay.
- [ ] **The fork, the commit-point list, entry 11.** The run driver makes this commit on the script-driven path when it reaches the step, and the session's own point is then skipped, as entry 5 says of the observations.
- [ ] **The core, `## Phase D — Done`.** Change only the **`Dd` resolved** bullet: the driver runs the statistics step, the observations step and the digest step, and the engine session enters at `D`. The script-driven paragraph above it and the **`Dd` still open** bullet stay word for word.
- [ ] **The ledger document, §1.5.** The sentence that the run driver owns `Ds` and `Do` on the script-driven path names `Ds`, `Do` and `Dc`.
- [ ] **The flow document.** In the *"Routing of the planning loop"* row, add the digest graph after the observations graph: no agent session, the digest committed with `Dc` ticked. In `## Clarification digest`, say that the run driver writes the blocks on the script-driven path, quoting both files whole, and that an engine session writes them otherwise. Say there too that the driver ticks `Dc` alone when the branch never parked, or when the write or commit failed. The heading and the meaning of an absent file stay.

**Verification:**

- `git grep -n -e "session enters at .Dc" -- plugin` prints nothing.
- `git diff` of the core changes the **`Dd` resolved** bullet and nothing else, and that bullet says nothing of how the driver writes, commits or ticks.
- Walk the fork as a session entering at `D` with `Dc` `[x]`: it reads no digest policy, writes no digest, and reaches the completion check and D.2.
- Walk it as a session entering at `Dc` with `Dc` `[ ]`: every instruction it followed before still applies.
- `### D.1 Write the first branch-statistics file (pre-user-review)` is unchanged in `git diff`: the run driver cuts a prompt from it. So is `### 1.3 Templates` in the ledger document.
