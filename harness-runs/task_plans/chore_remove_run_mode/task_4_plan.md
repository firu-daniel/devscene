### Task 4 — Remove the run mode from the task-plan writing core

**Goal:** `plugin/instructions/task_plan_writing_instructions_core.md` stops reading the task prompt for a run mode. It stops passing `--skipped` to the walker, stops describing a run-mode UI-test terminal state, and stops owing a `📌 Run mode:` line. A planning run's gates are then skipped only by the walker's `phases.*` predicates.

**Depends on:**
- Task 1, which removed the graph's `run_mode_skips_*` entries, so the walker prints no `passed-by-exclusion` skip and no `run-mode-skipped` report for this flow.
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
  - Delete the paragraph **A run-mode skip is a third terminal state.**
  - The loop's terminal states are now an `outcome` of `PASS`, the **No-UI short-circuit**, and the loop not running because `phases.qa` is `false`. Correct any count of them in this file accordingly.
  - Do not change the heading or the fenced dispatch blocks under it. The run driver cuts prompts from them (`promptSource`).
- [ ] **`## Convergence`.**
  - Delete the `business_parity_review passed-by-exclusion` / `architecture_review passed-by-exclusion` clause, and keep the `business_parity_review skipped` (`phases.parity` false) sentence.
  - The `ui_test` bullet selects among three variants: `passed`, `no_ui`, `qa-phase-off`. Drop `run-mode-skipped` and "the run-mode variant".
  - Delete the hand-off bullet **The run mode you re-read at the gates:** and the `📌 Run mode: …` disclosure bullet.
  - Where the remaining text says "the two `📌` disclosure lines", it now says the one `📌 Dispatch additions: …` line. That bullet is unchanged.
- [ ] **`## What you must NOT do` and the sweep.**
  - Delete the two run-mode bullets: "Do NOT infer a run mode …" and "Do NOT paraphrase a run-mode directive …".
  - Leave the opening paragraph's "walks … in run mode itself" unchanged: that is GraphScene's execution mode, not the task prompt's section.
  - Do not touch the untrusted-input pointers or the two `## The markers` citations this file carries. `cli/test/untrusted-input-corpus.test.mjs` pins their counts.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|--skipped|<skipped>|passed-by-exclusion|📌 Run mode' -- plugin/instructions/task_plan_writing_instructions_core.md` prints only the opening paragraph's "in run mode itself" (GraphScene's execution mode).
- `git grep -n -E '^[0-9]+\. \*\*' -- plugin/instructions/task_plan_writing_instructions_core.md` shows `## Setup` numbered 1–6 with no gap.
- `git grep -c -F 'untrusted_input.md` → `## The markers`' -- plugin/instructions/task_plan_writing_instructions_core.md` prints the same count as the same `git grep -c -F` run against `HEAD` (`git grep -c -F '<same string>' HEAD -- plugin/instructions/task_plan_writing_instructions_core.md`).
- Every `promptSource` heading in `cli/templates/scripts/flows/task_plan_writing.graph.json` is still present verbatim in this file: `### 1. Spawn \`task-plan-writer\``, `### 2. Business-parity review (plan-review mode)`, `### 3. Architecture review (plan-review mode)`, `### 4. Spawn \`task-plan-reviewer\``, `### 1. Spawn \`ui-tests-plan-writer\``, `### 2. Spawn \`ui-tests-plan-reviewer\``.
