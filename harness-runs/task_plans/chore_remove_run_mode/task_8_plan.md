### Task 8 — Remove the run mode from the user-review fixes core and its autonomous fork

**Goal:**
- The user-review fix loop stops reading a run mode.
- Its QA phase is skipped only by `phases.qa`, by an absent plan's `no_ui`, or, in the autonomous fork, by the remote-job exclusion.
- Its docs override is skipped only by `phases.docs`.
- Its Done summary reports every skip by the provenance that closed it, and carries no `📌 Run mode:` line.

**Depends on:**
- Task 3, which leaves `R4` with two `[-]` provenances: `phases.qa` on the recorded `phases:` line and `qa` on `remote-skipped:`. Any `[-]` already on disk stays resolved (`plugin/instructions/autonomous_pause_and_ledger.md` §1.3, §1.5).
- Task 6, which added to the orchestration core's `### D.2` the arm worded exactly `skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)` for a `[-]` that neither provenance explains. This task adds the same arm, byte-identical, to this core's QA bullet.

**Where this task stops.** The fix-plan half is Task 7's, and `run_mode_instructions.md` is deleted by Task 9.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] **Core: `## Setup` and `## Phase QA`.**
  - Delete `## Setup` step 6, **Establish the run mode for this session**, whole. It is the last Setup step.
  - In `## Phase QA`, delete the **Gate — re-read the run mode.** paragraph and its three follow-on bullets.
  - Keep the `phases.qa` gate and the always-augment rule.
  - Restate the `R4` provenance paragraph for the grounds that remain: `phases.qa` read off the recorded `phases:` line, and the fork's execution-environment ground with its existing pointer.
- [ ] **Core: the Done summary and `## What you must NOT do`.**
  - In the QA (Phase QA) bullet, delete the "skipped by run mode" arm and add the ledger-seeded arm quoted above.
  - Restate any "not interchangeable" sentence so it compares the arms that remain.
  - Delete the `📌 Run mode: …` disclosure bullet.
  - Delete the two bullets "Do NOT infer a run mode …" and "Do NOT paraphrase a run-mode directive …".
- [ ] **Autonomous fork.**
  - In the `R4` flip bullet and **Resume-from-ledger**, every list of `[-]` provenances drops "a run mode" / "by a run mode carrying `qa`".
  - In the docs override, delete the **Gate — re-read the run mode.** paragraph. The `phases.docs` gate at that override's head stays.
  - In `## Override K`, the sentence "An `R4` seeded `[-]` on this ground is therefore never reported as one of the core's run-mode, configuration or `no_ui` provenances" drops "run-mode".
  - Check the Phase D paragraph that names the core's QA arm, and change it only where it names a run-mode arm.
- [ ] **Sweep.** Grep both files with the verification grep below, and resolve every hit that still treats the run mode as an input. Leave untouched the one `## The markers` citation the autonomous fork carries, which `cli/test/untrusted-input-corpus.test.mjs` pins at 1.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|skipped ids|skipped:|📌 Run mode' -- plugin/instructions/user_review_fixes_instructions_core.md plugin/instructions/user_review_fixes_instructions_autonomous.md`: every hit names the ledger's kept `## Run mode` heading (Override K's condition), never a run mode as an input.
- `git grep -n -F 'seeded `[-]` at ledger creation' -- plugin/instructions/user_review_fixes_instructions_core.md plugin/instructions/plan_orchestration_instructions_core.md` shows the arm worded identically in both cores.
- `git grep -c -F 'untrusted_input.md` → `## The markers`' -- plugin/instructions/user_review_fixes_instructions_autonomous.md` prints the same count as the same command run against `HEAD`.

**Deviations from plan:**
- `## Phase QA`: of the run-mode gate's three follow-on bullets, the second ("The three skips have different provenances…") was restated as a standalone two-skip paragraph (`no_ui` vs `phases.qa`) rather than deleted, because the Done summary's QA bullet cites `## Phase QA` as where the distinction is stated; the other two bullets and the gate paragraph were deleted.
- Autonomous fork **Resume-from-ledger**: the provenance list, after dropping the run-mode ground, names the recorded `remote-skipped:` line beside the `phases.*` flag, so it matches the `R4` flip bullet and `autonomous_pause_and_ledger.md` §1.3's `remote-skipped: qa` → `R4` seeding.
- Tree-guard run: the six selected guards ran as one `npm test --workspace cli -- …` call whose output was piped through `grep`, against the single-file rule; the TAP counts read `# tests 89`, `# pass 89`, `# fail 0`, and the exit status was not captured.
