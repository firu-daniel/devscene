### Task 6 — Remove the run mode from the orchestration core, its autonomous fork and the semi-autonomous implement command

**Goal:** The implementation half stops reading a run mode. With no `phases.*` switch over it, Phase A2 (architecture review) always runs. Phases A1.5, E and the docs phase are skipped only by their `phases.*` gate, or, for E, by the remote-job exclusion. The Done summary reports every skip by the provenance that actually closed it, and it carries no `📌 Run mode:` line.

**Depends on:** Task 3, which made the ledger's two `[-]` provenances a `phases.*` flag (the block's `phases:` line) and the execution environment (`remote-skipped:`). The template now seeds no `A2g` / `A2f` `[-]`. An entry already `[-]` in a ledger on disk stays resolved whatever wrote it (`plugin/instructions/autonomous_pause_and_ledger.md` §1.3, §1.5). This task restates none of that.

**Where this task stops.** The planning half is Tasks 4 and 5's, the user-review engine Tasks 7 and 8's, and `run_mode_instructions.md` is deleted by Task 9.

**The one new arm.** A `[-]` that neither a `phases.*` flag nor `remote-skipped:` explains can only have been seeded by a ledger written before this branch. The Done summary reports such a phase as:

> skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)

This task adds that arm to the core's Phase A1.5, A2 and E bullets. Task 8 adds the same arm, worded identically, to the user-review core.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/commands/branch-implement-plan-semi-autonomous.md`

**Work:**

- [ ] **Core: `## Setup` and the phase gates.**
  - Delete `## Setup` step 6, **Establish the run mode**, whole. It is the last Setup step, so nothing renumbers.
  - In `## Phase A1.5`, delete the **Gate — re-read the run mode.** paragraph. Keep the "Skip this phase unless `phases.parity` is `true`" line, and keep the ledger-marker sentence restated for that one gate.
  - In `## Phase A2`, delete the **Gate — re-read the run mode.** paragraph. Delete "**or was skipped by run mode**" from the run condition and from `## Phase B`'s opening line, which reads "Once Phase A2 … has passed:".
- [ ] **Core: `## Phase E`.**
  - Delete the **Gate — re-read the run mode.** paragraph and its two follow-on bullets.
  - Keep the `<ui_test_index>`-absent skip and the `phases.qa` gate at the head of the phase.
  - Restate the provenance paragraph for the two gates that remain: an absent plan, which is the flow's own finding, and `phases.qa`, read off the recorded `phases:` line. The fork's execution-environment ground keeps its existing pointer.
  - Restate the sentence "the run-mode one from its `skipped:` line, the configuration one from its `phases:` line" so it names only the `phases:` line.
- [ ] **Core: `### D.2` and `## What you must NOT do`.**
  - Phase A1.5 bullet: delete the "skipped by run mode (authority: … `### Run mode`)" arm, and add the new arm above.
  - Restate the "Those two exclusions are **not** interchangeable" sentence, which compared the run mode with configuration, as: "the configuration arm and the ledger-seeded arm are not interchangeable: the first is read off the recorded `phases:` line, the second only from a `[-]` that line does not explain".
  - Phase A2 bullet: replace its run-mode arm with the new arm.
  - Phase E bullet: delete the run-mode arm, add the new arm, and restate "The three exclusion arms" so it names the arms that remain.
  - Delete the `📌 Run mode: …` disclosure bullet.
  - Delete the two `## What you must NOT do` bullets that start "Do NOT infer a run mode" and "Do NOT paraphrase a run-mode directive".
- [ ] **Autonomous fork.**
  - In **Flow-progress ledger — Implementation flip points**, "by an authored run mode **or** by a `phases.*` flag that is `false`" becomes "by a `phases.*` flag that is `false` or by the recorded `remote-skipped:` line".
  - `A1.5g` / `A1.5f`: "whether by a run mode carrying `parity` or by `phases.parity` being `false`" becomes "by `phases.parity` being `false`".
  - `A2g` / `A2f`: replace "a run mode is its only skip provenance" with two facts. The template never seeds the pair `[-]`. A pair a ledger already carries `[-]` is resolved and never flipped. Keep the rest of the bullet.
  - `E`: drop "by a run mode carrying `qa`".
  - **Resume-from-ledger**: drop "by a run mode carrying its id or".
  - `## Override H`: delete the **Gate — re-read the run mode.** paragraph, including its sentence naming `run_mode_instructions.md`'s `## Activation`. The `phases.docs` gate that already governs the override stays.
  - `## Override K`: drop the "run-mode" member from any list of core provenances it names.
- [ ] **The semi-autonomous implement command and the sweep.**
  - In `branch-implement-plan-semi-autonomous.md`, keep the task-prompt existence check. Delete the sentences from "Having confirmed it exists, run `grep -nE '^#+ *Run mode' …`" to "…none of it is restated here."
  - Sweep all three files with the verification grep below, and resolve every hit that still treats the run mode as an input.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|skipped ids|skipped:|📌 Run mode' -- plugin/instructions/plan_orchestration_instructions_core.md plugin/instructions/plan_orchestration_instructions_autonomous.md plugin/commands/branch-implement-plan-semi-autonomous.md`: every hit names the ledger's kept `## Run mode` heading (Override K, the `### 1.3` pointer), never a run mode as an input.
- `git grep -n -F 'seeded `[-]` at ledger creation' -- plugin/instructions/plan_orchestration_instructions_core.md` lists the A1.5, A2 and E bullets of `### D.2`.
- `git grep -n -F -e '## Phase A1.5' -e '## Phase A2' -e '## Phase E — QA testing' -e '### D.2' -e '### G.1 Run the gates' -e '## Phase G — Run gates' -- plugin/instructions/plan_orchestration_instructions_core.md` still lists every cited heading, unrenamed.
