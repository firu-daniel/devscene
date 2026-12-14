### Task 5 — Skip the observations step when its entry is resolved, in the autonomous task fork

**Goal:** Make an engine session that finds `Do` resolved write no observations, and leave the step as it is today when `Do` is open.

**Depends on:** Task 4, whose section `## The script-driven path — what the run driver writes` in `plugin/instructions/improvement_observations_instructions.md` owns the rule: with `Do` resolved the session writes nothing and skips the step; with `Do` open it runs the step as before. This task points there and restates none of the driver's behaviour.

**The ledger entries named here.** The task engine's Phase D entries, in order: `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest, `D` completion check.

**Where this task stops.** `user_review_fixes_instructions_autonomous.md` and its entry command are not touched. The digest, the completion check and the Done summary keep their text.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`

**Work:**

- [ ] **Override I, the opening.** Add the condition before the bullets: when `Do` is already resolved, as it is after the run driver ran the step, skip this override whole. Point to the module's new section.
- [ ] **Override I, One write per run and Skipped entirely.** Scope both to a session that runs the step. The sentence on an already tracked file no longer ties that case to a script-driven planning run.
- [ ] **Override I, Ledger / resume.** `Do` belongs to whichever of the two runs the step: the run driver, or this session. The flip rules stay.
- [ ] **The commit-point list, entry 5.** Say that the run driver makes this commit on the script-driven path when it reaches the step, and that the session's own point is then skipped.
- [ ] **The entry command, `## Retaining improvement observations — read before step 1`.** A session that resumes with `Do` resolved reads neither passage and retains nothing. Every other session reads both, as now.

**Verification:**

- Walk the fork as a session entering at `Dc` with `Do` `[x]`: it reads no intake policy, writes no observation, makes no observations commit, and reaches Override J.
- Walk it as a session entering at `Do` with `Do` `[ ]`: every instruction it followed before still applies.
- `git diff --stat` lists only the two targets.

**Deviations from plan:**

- Override I's sentence on an already tracked file carried no tie to a script-driven planning run, so there was none to remove. It is scoped to a session that runs the step, whoever committed the file.
- **Assumption:** the entry command reads the flow-progress ledger before the two passages, and a missing ledger counts as `Do` not resolved, so a first launch reads both as now. Reversible: one paragraph in the command.
