### Task 5 — Remove the run mode from the task-plan forks and the planning entry commands

**Goal:** The autonomous and semi-autonomous planning forks, and the two commands that enter them, stop reading the task prompt for a run mode. They stop recording one in the ledger, describing a run-mode UI-test skip, and emitting a `📌 Run mode:` line. The ledger-creating fork writes the `## Run mode` block in the shape Task 3 fixed.

**Depends on:**
- Task 3. The block the autonomous fork writes is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`: the heading `## Run mode`, then `- phases: …` and `- remote-skipped: …`, with no `Source:`, `- skipped:` or `- ignored:` line. `[-]` is seeded only from a `false` `phases.*` flag, or from `remote-skipped: qa` for `E` (§1.4). This task restates none of that and cites §1.3–§1.5 as the fork already does.
- Task 4, which deleted the core's `## Setup` step 6 (the run-mode step and its **Who reads first.** rule) and renumbered **Start or continue the walker.** from step 7 to step 6. It also left the core's UI-test-plan loop with **four** terminal states — an `outcome` of `PASS`, the No-UI short-circuit, the seeded `P2`, and the loop not running because `phases.qa` is `false` — two of them the loop never running. Its `## Convergence` words the seeded variant `ui_test: skipped — P2 was seeded [-] when the ledger was created`.
- Task 1, whose `ui_writer` skip entry `ledger_p2_skipped` makes the walker print `skip: ui_writer skipped` and report `ui_test seeded-skipped` when the ledger already holds `P2` `[-]` and `phases.qa` is `true`, routing straight to `commit_task_plan` without any `--flip P2`.

**Where this task stops.** The implementation-half fork and the semi-autonomous implement command are Task 6's. The user-review fork and command are Task 7's.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/commands/branch-start-plan-semi-autonomous.md`

**Work:**

- [ ] **Autonomous fork → `## Override 5`.**
  - Rename the paragraph **Record the run mode in that same write.** to **Record the phase lines in that same write.** Its body says that the creation act also writes the ledger's `## Run mode` block, its `phases:` and `remote-skipped:` lines, and marks a `[-]`-eligible entry `[-]` when the `phases.*` flag gating it is `false` or the launch prompt's remote-job clause excludes it (`E`, never `P2`). It is still one write and one commit.
  - Drop "when a `skipped:` id names it", "all three provenances" (now two) and the closing pointer to `run_mode_instructions.md`.
  - Delete the **Who reads first.** paragraph whole.
  - Restate **What the idempotency rule then buys.** without the task prompt. On a resume the ledger is read, not reset, so the block recorded at creation governs the branch. A mid-branch `phases.*` edit is canonical-doc §1.4's tie-break.
- [ ] **Autonomous fork, the rest.**
  - In the `P2` bullet, "whether by a run mode carrying `qa` or by `phases.qa` being `false`" becomes "by `phases.qa` being `false`".
  - In **Resume-from-ledger (planning)**, "starts the walker at the core's `## Setup` step 7" becomes "step 6". "the loop a run mode carrying `qa`, or `phases.qa` being `false`, switched off" becomes "the loop `phases.qa` being `false` switched off".
  - The fork's two **convergence-condition enumerations** of the UI-test-plan loop's terminal states end up naming the same four states as the core's `## Convergence` after Task 4: an `outcome` of `PASS`, `no_ui`, `phases.qa` being `false`, and the ledger already holding `P2` `[-]`. Neither names a recorded skipped id or an authored exclusion.
    - In `### <terminal_handoff> — no approval gate`, its first bullet ("When the core's `## Convergence` condition is met — …"): the clause "**or** never ran, because `qa` is among the recorded skipped ids (an authored exclusion rather than a writer's finding — equally not an error)" becomes "**or** never ran, because the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped` — a mark recorded before the walk reached the loop rather than a writer's finding, equally not an error)".
    - In `## Override 4` → **Trigger (when it fires).**: the clause "**or** never ran, because `qa` is among the recorded skipped ids — an authored exclusion rather than a writer's finding, equally not an error" becomes "**or** never ran, because the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped`) — a mark recorded before the walk reached the loop rather than a writer's finding, equally not an error". The rest of the paragraph, including "the same single point Override 3 fires at", stays.
  - In `### <terminal_handoff> — no approval gate`, the bullet "Still **emit the same short convergence summary**" changes in two places:
    - the fourth variant "when that loop never ran because `qa` is among the recorded skipped ids, emit `ui_test: skipped by run mode` in place of the index path + count" becomes the seeded variant: "when that loop never ran because the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped`), emit `ui_test: skipped — P2 was seeded [-] when the ledger was created` in place of the index path + count". Its parenthesis — no writer ran, so the variant never borrows the `no_ui` wording and never carries a writer's `reason` — stays;
    - the sentence "Emit the mandatory `📌 Run mode: …` disclosure line too, …" is deleted to the end of that sentence.
    
    The `📌 Dispatch additions: …` line and the other three UI-test variants stay, so the summary names one variant per terminal state the core's `## Convergence` enumerates.
  - In `## Override 3`, the paragraph **Run-mode skip (a second, separate do-nothing path).** is renamed **Seeded `P2` (a second, separate do-nothing path).** Its body: when the walker skipped the core's `## UI-test-plan write loop` because the ledger already held `P2` `[-]`, no UI-test plan file was written — nothing to commit; skip this commit and its push, create no empty commit, raise no error. Keep it separate from the `no_ui` clause: `no_ui` is the writer's own finding, this is a mark recorded before the walk reached the loop, with no writer dispatched, and the summary reports them in different words (see `<terminal_handoff>`).
  - In `## What this file does NOT redefine`, "the `phases.qa` gate and the `qa` run-mode skip" becomes "and the `phases.qa` gate".
- [ ] **Semi-autonomous fork.**
  - In the hand-off steps, delete the clause "or `qa` is among the recorded skipped ids (the loop never ran because the run mode excluded QA — see below)", and any run-mode UI-test variant the summary step reports.
  - In step 5, delete the sentence that emits the `📌 Run mode: …` line. The `📌 Dispatch additions: …` sentence stays unchanged.
  - In `## What this fork does NOT redefine`, apply the same "`qa` run-mode skip" deletion as in the autonomous fork.
- [ ] **The two commands.**
  - `branch-start-plan-autonomous.md` step 4: the bold lead becomes **Confirm the task prompt exists** without "and establish its run mode". Delete the sentences from "Having confirmed it exists, run `grep -nE …`" to "…none of it is restated here." The missing-prompt stop and the prompt-injection screen sentence stay.
  - Step 4a.2: "Apply only its **Create the ledger at Setup.**, **Record the run mode in that same write.** and **Who reads first.** paragraphs" becomes "Apply only its **Create the ledger at Setup.** and **Record the phase lines in that same write.** paragraphs", followed by the unchanged `P0` clause.
  - Step 5: the count stays "**four**, two of which are that loop never running at all", and the parenthesis "(`phases.qa` is `false`, or `qa` is among the recorded skipped ids)" becomes "(`phases.qa` is `false`, or the ledger already held `P2` `[-]`)" — the same count and the same never-running states as the core's `## Convergence` after Task 4.
  - `branch-start-plan-semi-autonomous.md` step 2: the same deletion as step 4, keeping the existence check and its stop.
  - Grep both commands for `Record the run mode`, `Who reads first` and `step 7`, and leave no stale citation.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|skipped ids|skipped:|Who reads first' -- plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/task_plan_writing_instructions_semi_autonomous.md plugin/commands/branch-start-plan-autonomous.md plugin/commands/branch-start-plan-semi-autonomous.md`: every hit names the ledger block's kept heading `## Run mode`, never a run mode as an input.
- `git grep -n -F 'recorded skipped ids' -- plugin/instructions/task_plan_writing_instructions_autonomous.md` prints nothing.
- `git grep -n -F 'ui_test seeded-skipped' -- plugin/instructions/task_plan_writing_instructions_autonomous.md` lists `<terminal_handoff>`'s convergence-condition bullet, its summary bullet and `## Override 4` → **Trigger (when it fires).**, so every enumeration of the loop's terminal states names the seeded `P2`.
- `git grep -n -F 'P2 was seeded [-] when the ledger was created' -- plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/task_plan_writing_instructions_core.md` lists the fork's `<terminal_handoff>` variant and the core's `## Convergence` variant, worded identically.
- `git grep -n -F 'two of which are that loop never running' -- plugin/commands/branch-start-plan-autonomous.md` prints step 5, and its parenthesis names `phases.qa` and the seeded `P2` only.
- `git grep -n -F 'Record the phase lines in that same write.' -- plugin` lists the fork's paragraph and the command's step 4a.2, and no other site.
- `git grep -n -F 'commit-on-branch.sh' -- plugin/instructions/task_plan_writing_instructions_autonomous.md` lists the same calls, with the same arguments, as `git grep -n -F 'commit-on-branch.sh' HEAD -- plugin/instructions/task_plan_writing_instructions_autonomous.md`: no commit call was edited.
