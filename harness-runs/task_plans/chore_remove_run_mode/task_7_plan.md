### Task 7 — Remove the run mode from the user-review fix-plan flows and the user-review entry command

**Goal:** The user-review fix-plan loop stops reading the task prompt for a run mode. Step 7's business-parity gate is skipped only by `phases.parity`, and step 8's architecture gate always runs. The autonomous fork writes the ledger block in the shape Task 3 fixed, and no hand-off owes a `📌 Run mode:` line.

**Depends on:** Task 3. Its `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` user-review block is the heading `## Run mode`, then `- phases: …` and `- remote-skipped: …`. §1.4 seeds `R4` `[-]` on two grounds only: `phases.qa` `false` on the recorded `phases:` line, or `qa` on the recorded `remote-skipped:` line, re-recorded on a re-seed from that round's launch prompt. This task restates none of it.

**Where this task stops.** The user-review fixes half (`user_review_fixes_instructions_core.md` and its autonomous fork) is Task 8's. `run_mode_instructions.md` is deleted by Task 9.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] **Core: the preamble and the gates.**
  - Delete the **Run mode — resolve it once `<branch>` is known, before the step-7 gate.** paragraph and its **Who reads first.** paragraph.
  - In step 6's **The round's set — due gates, join, held binding.**, the due gates become "step 7 unless `phases.parity` is `false`, and step 8 always".
  - Delete step 7's **Gate — re-read the run mode.** paragraph. Its `phases.parity` skip rule stays, as does that rule's "the join counts it exactly as an `outcome` of `PASS`" if the step already states it; otherwise move that one clause onto the `phases.parity` rule.
  - Delete step 8's **Gate — re-read the run mode.** paragraph whole.
- [ ] **Core: `## Convergence` and the hand-off.**
  - Restate the convergence condition. Both gates PASS on one round, and a gate `phases.parity` excluded counts as passed, so when `phases.parity` is `false` convergence is the architecture gate's PASS alone.
  - Delete the "a round whose run mode skips `parity`, `architecture` or both" clause.
  - Delete the `📌 Run mode: …` disclosure bullet, and any "two `📌` lines" wording around it. The `📌 Dispatch additions: …` line stays.
  - Do not touch the two `## The markers` citations this file carries. `cli/test/untrusted-input-corpus.test.mjs` pins their count at 2.
- [ ] **Autonomous fork.**
  - Rename **Record the run mode on the create and re-seed paths.** to **Record the phase lines on the create and re-seed paths.**
  - In its **create** and **re-seed** bullets, `R4`'s grounds become two: `phases.qa` `false` on the recorded `phases:` line, or `qa` on the recorded `remote-skipped:` line. The re-seed "inherits the configuration and its own execution environment as they stand now". Drop "the run mode".
  - Delete the closing pointer to `run_mode_instructions.md`.
  - Delete the **Who reads first.** paragraph whole.
  - In the `R1` bullet and the convergence-summary bullet, a gate passed by exclusion is one `phases.parity` excluded. Drop "whether the run mode excluded its `parity` / `architecture` id, or".
  - Drop any `📌 Run mode:` line or run-mode clause from the convergence summary.
- [ ] **Supervised flow and the entry command.**
  - In `user_review_fix_plan_writing_instructions.md` step 9, delete the sentence that emits the `📌 Run mode: …` line. The `📌 Dispatch additions: …` sentence stays.
  - In `branch-start-user-review-fix-autonomous.md`, delete the **Run mode — preflight, after step 5 and before step 6.** paragraph whole.
  - In step 6, restate the convergence sentence that names a run-mode-skipped gate so it names `phases.parity` only. Leave the rest of step 6 as it is.
  - Sweep the four files with the verification grep below, and resolve every hit that still treats the run mode as an input.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|skipped ids|skipped:|📌 Run mode|Who reads first' -- plugin/instructions/user_review_fix_plan_writing_instructions_core.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions.md plugin/commands/branch-start-user-review-fix-autonomous.md`: every hit names the ledger's kept `## Run mode` heading, never a run mode as an input.
- `git grep -c -F 'untrusted_input.md` → `## The markers`' -- plugin/instructions/user_review_fix_plan_writing_instructions_core.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` prints the same counts as the same command run against `HEAD` (`git grep -c -F '<same string>' HEAD -- <same paths>`).
- `git grep -n -F 'commit-on-branch.sh' -- plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` lists the same calls, with the same arguments, as the same command run against `HEAD`.
