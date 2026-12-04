### Task 4 — Remove the run mode from the task-plan writing core

**Goal:** `plugin/instructions/task_plan_writing_instructions_core.md` stops reading the task prompt for a run mode. It stops passing `--skipped` to the walker, stops describing a run-mode UI-test terminal state, and stops owing a `📌 Run mode:` line. A planning run's gates are then skipped only by the walker's `phases.*` predicates.

**Depends on:**
- Task 1, which removed the graph's `run_mode_skips_*` entries, so the walker prints no `passed-by-exclusion` skip and no `run-mode-skipped` report for this flow. It also added the `ui_writer` skip entry `ledger_p2_skipped`: when the ledger already holds `P2` `[-]` and `phases.qa` is `true`, the walker prints `skip: ui_writer skipped` and reports `ui_test seeded-skipped`, and the walk goes to `commit_task_plan` without flipping `P2`.
- Task 3, which fixed the ledger block. This core restates none of it.

**Where this task stops.** The two forks and the two planning entry commands quote this core's Setup step 6. They are Task 5's, which drops their copies of the "Who reads first" rule and repoints the walker-entry step number this task renumbers. `run_mode_instructions.md` is deleted by Task 9.

### Targets

- `plugin/instructions/task_plan_writing_instructions_core.md`

**Work:**

- [ ] **`## Setup`.**
  - Delete step 6, **Establish the run mode**, together with its **Who reads first.** paragraph.
  - Renumber step 7 (**Start or continue the walker.**) to 6.
  - In this file, repoint every reference to the old step 7 (`## Convergence`'s "because `## Setup` step 7 entered past it") to step 6.
  - Leave the reference to step 5 unchanged.
  - Grep this file for `step 6` and `step 7` afterwards and confirm that each remaining hit means the new numbering.
- [ ] **`## The walker`.**
  - Remove ` --skipped <skipped>` from the `start` and `next` forms in the fenced block.
  - Delete the sentences from **Pass `--skipped` only when no flow-progress ledger exists** to the end of that paragraph, i.e. everything about `<skipped>`.
  - In the printed-line list, `**skip: <node> <skipped|passed-by-exclusion>**` becomes `**skip: <node> skipped**`, since this graph no longer records `passed-by-exclusion`.
- [ ] **`## UI-test-plan write loop` → `### 1. Spawn ui-tests-plan-writer`.**
  - Replace the paragraph **A run-mode skip is a third terminal state.** with **A seeded `P2` is a third terminal state.** Its body says:
    - the walker's `skip: ui_writer skipped`, with `ui_test seeded-skipped`, means the ledger already held `P2` `[-]` when the loop was reached, so no plan is written and no reviewer is dispatched, and neither is owed;
    - `P2` is already resolved and is never flipped (`autonomous_pause_and_ledger.md` §1.5);
    - only a ledger seeded before the run's own configuration governed `P2` carries one with `phases.qa` `true`;
    - report it in neither the `no_ui` wording nor with a writer's `reason`, because no writer ran.
  - The loop's terminal states are now an `outcome` of `PASS`, the **No-UI short-circuit**, the seeded `P2`, and the loop not running because `phases.qa` is `false`. Correct any count of them in this file accordingly.
  - Do not change the heading or the fenced dispatch blocks under it. The run driver cuts prompts from them (`promptSource`).
- [ ] **`## Convergence`.**
  - Delete the `business_parity_review passed-by-exclusion` / `architecture_review passed-by-exclusion` clause, and keep the `business_parity_review skipped` (`phases.parity` false) sentence.
  - The `ui_test` bullet still selects among four variants: `passed`, `no_ui`, `qa-phase-off` and `seeded-skipped`. Replace `run-mode-skipped` with `seeded-skipped`, and "the run-mode variant" with the seeded variant, worded `ui_test: skipped — P2 was seeded [-] when the ledger was created`. That is the line Task 14's run driver hand-off narrates.
  - Delete the hand-off bullet **The run mode you re-read at the gates:** and the `📌 Run mode: …` disclosure bullet.
  - Where the remaining text says "the two `📌` disclosure lines", it now says the one `📌 Dispatch additions: …` line. That bullet is unchanged.
- [ ] **`## What you must NOT do` and the sweep.**
  - Delete the two run-mode bullets: "Do NOT infer a run mode …" and "Do NOT paraphrase a run-mode directive …".
  - Leave the opening paragraph's "walks … in run mode itself" unchanged: that is GraphScene's execution mode, not the task prompt's section.
  - Do not touch the untrusted-input pointers or the two `## The markers` citations this file carries. `cli/test/untrusted-input-corpus.test.mjs` pins their counts.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|--skipped|<skipped>|passed-by-exclusion|📌 Run mode' -- plugin/instructions/task_plan_writing_instructions_core.md` prints only the opening paragraph's "in run mode itself" (GraphScene's execution mode).
- `git grep -n -F 'seeded-skipped' -- plugin/instructions/task_plan_writing_instructions_core.md` prints the `### 1` paragraph and the `## Convergence` `ui_test` bullet. The value matches the `ui_writer` skip entry's report in `cli/templates/scripts/flows/task_plan_writing.graph.json`.
- `git grep -n -E '^[0-9]+\. \*\*' -- plugin/instructions/task_plan_writing_instructions_core.md` shows `## Setup` numbered 1–6 with no gap.
- `git grep -c -F 'untrusted_input.md` → `## The markers`' -- plugin/instructions/task_plan_writing_instructions_core.md` prints the same count as the same `git grep -c -F` run against `HEAD` (`git grep -c -F '<same string>' HEAD -- plugin/instructions/task_plan_writing_instructions_core.md`).
- Every `promptSource` heading in `cli/templates/scripts/flows/task_plan_writing.graph.json` is still present verbatim in this file: `### 1. Spawn \`task-plan-writer\``, `### 2. Business-parity review (plan-review mode)`, `### 3. Architecture review (plan-review mode)`, `### 4. Spawn \`task-plan-reviewer\``, `### 1. Spawn \`ui-tests-plan-writer\``, `### 2. Spawn \`ui-tests-plan-reviewer\``.

**Deviations from plan:**

- The Work list didn't name it, but `<skipped>` also had to come out of the `## Mode-contract bindings` paragraph's list of placeholders "bound below, at their point of use". With `## The walker`'s `<skipped>` definition gone, that list entry pointed at nothing, and the first Verification grep (`<skipped>`) would have matched it.
- The plan's `autonomous_pause_and_ledger.md` §1.5 is cited as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.5 Who flips`, the heading-citation form `.claude/context/plugin.md` → `## Citation` requires.
- The `untrusted_input.md` → `## The markers` count check was run with the shorter literal `## The markers`, because the full backtick-and-arrow string was refused by the run's permission layer. That literal gives 2 matches in the working tree and 2 at `HEAD`. The corpus test `cli/test/untrusted-input-corpus.test.mjs` also passed as a tree guard.
