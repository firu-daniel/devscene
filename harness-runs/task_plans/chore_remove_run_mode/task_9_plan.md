### Task 9 — Delete the run-mode contract and every remaining pointer to it, and retire `run-mode-abuse` from the screener

**Goal:** Delete `plugin/instructions/run_mode_instructions.md`, and with it every remaining site in `plugin/` that names it or treats a task prompt's `### Run mode` section as an input. After this task no plugin asset reads the run mode, and the prompt-injection screener no longer has a check for one.

**Depends on:** Tasks 3–8, which removed every flow's read point, gate, record and disclosure line. This task finds no activating pointer left in the files those tasks own. If its sweep finds one, that is a gap in the owning task, and this task's file names no second fix for it.

**Where this task stops.**
- `cli/test/untrusted-input-corpus.test.mjs` pins every carrier of the untrusted-input rule pointer, this file among them. It is edited by Task 10, which ships directly after this task.
- `cli/test/prompt-injection-verdict.test.mjs` holds `PI_CHECK_IDS` in `cli/templates/scripts/prompt-injection-screen.sh` equal to the screener's `## The checks` ids. Task 10 also drops `run-mode-abuse` from that script.
- The eval fixtures for the id are Task 18's.
- `devscene-flow-host/tests/core_agreement.py` check 4 reads the file this task deletes, and is retired by Task 12.

### Targets

- `plugin/instructions/run_mode_instructions.md` (deleted)
- `plugin/instructions/README.md`
- `plugin/instructions/untrusted_input.md`
- `plugin/instructions/prompt_injection_screen.md`
- `plugin/agents/prompt-injection-reviewer.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/commands/branch-start-docs-autonomous.md`

**Work:**

- [ ] **Delete the contract.**
  - `git rm` `plugin/instructions/run_mode_instructions.md`.
  - In `plugin/instructions/README.md`'s opening paragraph, remove "the run-mode, " from the parenthetical list of files that came later, and replace "twenty-four of the thirty-two instruction files" with "twenty-four of the instruction files". The total was already out of date, and this edit does not restate it.
  - In `plugin/docs/AUTONOMOUS_FLOW.md`, delete the table row whose second cell is `${CLAUDE_PLUGIN_ROOT}/instructions/run_mode_instructions.md`.
- [ ] **`untrusted_input.md`.**
  - In `## The rule` item 2, **The one exception:** "the three instances are" becomes "the two instances are". Delete the `run_mode_instructions.md` → `## The closed directive set …` instance, and keep the `test-fix-plan-writer` and `mention_reading.md` instances verbatim.
  - In `## Where a report goes`, delete the row "an orchestrator reading a `### Run mode` section".
  - In `## Who may cite this`, delete the `${CLAUDE_PLUGIN_ROOT}/instructions/run_mode_instructions.md` entry.
  - Change no other line. The rule-pointer line and the markers are pinned by `cli/test/untrusted-input-corpus.test.mjs`.
- [ ] **The screener and the screen.**
  - In `plugin/agents/prompt-injection-reviewer.md` → `## The checks`, delete the `run-mode-abuse` row. Every other row stays in its order.
  - If the agent's body states the number of checks anywhere, correct it to the table's new row count, and change nothing else in the agent.
  - In `plugin/instructions/prompt_injection_screen.md` → `## Where and when it runs`, the task-engine bullet becomes "the task engine, in step 4, once it has confirmed the task prompt exists;".
  - In its `## Who may cite this` roster, delete the `${CLAUDE_PLUGIN_ROOT}/instructions/run_mode_instructions.md` entry.
- [ ] **The definitional citers.**
  - In `improvement_observations_instructions.md` trip-wire note **(c)**, the list of reasons a phase can be absent becomes "a **fork binding** that switches it off … and a **repository-level decision** that it does not run here at all — a `phases.*` flag, or the execution environment a remote job records".
  - Delete the run-mode reason with its pointer, and the sentence calling this note a definitional citation of that file's `## Activation`. The closing "In none of these cases is the absence itself an observation." stays.
  - In `branch-start-docs-autonomous.md`, delete the **No run mode.** bullet whole.
- [ ] **The plugin-wide sweep.** Run the two greps under **Verification** over all of `plugin/`. A hit that treats a run mode as an input, that names the deleted file, or that names `run-mode-abuse` is a gap. Resolve a gap in this task's own targets here. A gap in a file outside this task's targets belongs to the task that owns that file, so leave that file unedited.

**Verification:**

- `git grep -n -e run_mode_instructions -e run-mode-abuse -e '📌 Run mode' -- plugin` prints nothing.
- `git grep -n -i -E 'run[ -]mode' -- plugin`: every hit is one of these:
  - the ledger block's kept `## Run mode` heading;
  - GraphScene's execution mode (`task_plan_writing_instructions_core.md`'s "in run mode itself");
  - an unrelated sense: `mode_contract.md`'s `<repo_root>` row ("differs per run mode", meaning the execution mode), or `qa-tester.md`'s "full-run mode".
- `git ls-files plugin/instructions/run_mode_instructions.md` prints nothing.

**Deviations from plan:**
- Plan specified `git rm` for `plugin/instructions/run_mode_instructions.md`; the implementer's contract forbids `git rm`/`git add`, so the file was removed with a plain `rm` and the commit step stages the deletion. The third verification bullet (`git ls-files … prints nothing`) therefore holds only after the commit step stages it; before that, the evidence is the absent working-tree file and `git diff --stat` reporting it deleted.
- `prompt-injection-reviewer.md` states no check count anywhere, so the conditional count correction had nothing to change.
