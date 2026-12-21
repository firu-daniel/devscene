### Task 7 — State the round's entries in the observations and digest modules, the command and the flow document

**Goal:** Correct the plugin files that still describe a user-review round's closing steps as owning no ledger entry, or that list the round's driver rows without the new one.

**Depends on:**

- Task 4, which defines the round's closing entries `R5d` docs, `R5s` statistics, `R5o` observations, `R5c` digest and `R5`, in `plugin/instructions/autonomous_pause_and_ledger.md`.
- Task 6, after which the autonomous user-review fork's Overrides I and J name `R5o` and `R5c` as the entries the observations and digest steps own. The task fork's Overrides I and J already name `Do` and `Dc`. Every fork that activates these two modules now names an entry the step owns.

**Where this task stops.** Only the two autonomous forks activate the observations and digest steps, so the modules' arms for a step that owns no entry are now read by nobody and are removed, never kept for a future flow. The run driver runs neither step for a round. On a round the driver started, it still writes its own sections into the intake file. The docs phase module already says *"Where the activating override names a flow-progress ledger entry"* and is not edited.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/clarification_digest_instructions.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **The observations module.**
  - The seam sentence (*"which ledger entry it owns, or the terminal entry it must precede"*) names only the entry the step owns.
  - In `## The script-driven path — what the run driver writes`, the user-review session's entry decides as the task session's `Do` does: resolved, skip the step; open, run it. Keep *"On a round the run driver started, add no entry for an occurrence a driver section already reports."*
  - Make the **Where the step owns a ledger entry** conditionals in `## Where it runs & the non-blocking rule` and `## Commit mechanics` unconditional.
  - Remove `## Ledger / resume`'s **Where the step owns no entry** paragraph.
- [ ] **The digest module**, the same edits. The seam sentence names only the entry. In `## The script-driven path — what the run driver writes`, *"ignore `Dc`"* becomes the entry deciding as `Dc` does, and the driver writes no round digest. Make the **Where the step owns a ledger entry** conditionals in `## Where it is written` and `## Commit mechanics` unconditional. Remove `## Ledger / resume`'s **Where the step owns no entry** paragraph and the no-entry clause of the paragraph after it.
- [ ] **The fix-plan fork.** The bullet *"Never append a pair of any other `user_review_fix_planning` origin, or of any `user_review_fixes`, `user_review_ui_test_plan` or `user_review_run_gates` origin."* adds `user_review_branch_statistics`.
- [ ] **The engine command.** In **A round the run driver started — after step 3.**, after the `RG` clauses, add that Phase D starts at its first open closing entry. Where `R5d` is resolved it runs no docs phase. Where `R5s` is `[x]` it also dispatches no `statistics-plan-writer`.
- [ ] **`AUTONOMOUS_FLOW.md`.**
  - The *"Unattended hands-on-review entry point"* row gains, after the Run gates graph, `flows/user_review_branch_statistics.graph.json`: it updates the round's branch statistics once the Run gates pass and the docs entry is resolved, and commits them with `R5s` ticked. The session then starts at the first open closing entry.
  - **6. The closing phase (Phase D).**: in both engines the docs phase, the statistics, the observations, the digest and the completion check with its Done summary each have their own ledger entry.

**Verification:**

- `grep -n -e "owns no entry" -e "terminal entry it must precede" -e "ignore \`Do\`" -e "ignore \`Dc\`" plugin/instructions/improvement_observations_instructions.md plugin/instructions/clarification_digest_instructions.md` prints nothing.
- Read each module with the task fork's Overrides I and J: what the session does for `Do` and `Dc` is unchanged.
- Read each module with the user-review fork's Overrides I and J as Task 6 leaves them: the step ticks `R5o` or `R5c`, on its commit or alone, and a resume that finds the entry resolved skips the step.
- `git grep -n "user_review_branch_statistics" -- plugin` shows the fix-plan fork's bullet, the user-review fork's resume sentence and the `AUTONOMOUS_FLOW.md` row.

**Deviations from plan:**

- **Assumption:** to make the observations module's conditional unconditional, its bold anchor **Where the step owns a ledger entry.** was renamed **Flipping the ledger entry.**, and both in-file citers were updated. `git grep -n "Where the step owns"` outside the two modules finds no other citer. Reversible: a one-word heading edit.
- Out of this layer's path: `docs/instruction-files.md` still carries *"Where the step owns no ledger entry, it runs before the flow's last flip."*, which is now stale. It belongs to a catch-all-layer edit.
