### Task 5 — Bring the two code-review files to the bar

**Goal:** Leave the supervised review flow and its fix flow as steps. Cut the account of what the reviewer's own definition covers and the second statements of one rule.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; step numbers 1 to 6 of `## Flow`, because `branch-reviewer.md` cites step 2; both `Write branch statistics. …` prompts and the `Update branch statistics. …` one; the command names; the label `task_supervised`. Each file keeps its citations of `agent_return_contract.md` and of `unit_loop_core.md` → `## The test-run rule`, because `docs/instruction-files.md` lists it as a citer.

### Targets

- `plugin/instructions/code_review_instructions.md`
- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/user_review_fixes_instructions.md`, shared sentences only
- `plugin/instructions/task_plan_implementation_instructions.md`, one sentence
- `plugin/agents/user-review-fix-plan-writer.md`, one clause

**Work:**

- [ ] **Shared sentences, in every file that has them.**
  - `<scripts_dir>` row of the two code-review files and of `user_review_fixes_instructions.md`: end it after `the generated wrapper scripts live in.`
  - In the two fix files, cut `Never run it after each item.` The sentence before it already says when to run the phase.
  - In the two fix files and in `task_plan_implementation_instructions.md`, cut the sentence opening `Do **not** read all per-`. The one before it says to read only the file of the current item.
  - In the statistics step of all three review files, cut `: the write is this step's last act` and make the last sentence ``This is this dispatch's `error` route.``
- [ ] **`code_review_instructions.md`, steps 1 to 3.**
  - Step 2: cut the sentence on what the story index carries and where the per-task files are. `branch-reviewer.md` → `## Process` step 2 states both. Replace the paragraph opening ``The `branch-reviewer` agent's system prompt already covers`` with ``Add nothing else to the prompt: the agent's own definition says how it reviews and what it writes.`` Then cut the `<parity_vocabulary>` / `<reference_impl>` row, which nothing else uses.
  - Step 3: cut the last line, on the reconciliation field.
- [ ] **`code_review_instructions.md`, steps 4 to 6.**
  - Step 4: ``**If anything in the review is unclear or seems off**, ask the user. If the user wants a deeper pass on one area, dispatch `branch-reviewer` again with a focused prompt that names the layer's `path` from `<layer_path_map>`, or a subtree of it, and the checks of that layer's `conventions` document to look at.``
  - Step 5: ``**After the user approves**, go to step 6. The review is already on disk: do not write or duplicate it.`` Then the two paths, with the round suffix of the folder.
  - Step 6: cut `a clean branch gets its … in two steps`, keeping that the step runs only when the list has no `[ ]` entry, and that a Nice to Have is an entry too. In the `fail` bullet cut `— a clean pass has no fix flow to return to`. Replace the paragraph on findings with ``**If there are findings to fix, write no statistics here**: `/devscene:branch-implement-review` writes them once every item is `[x]`.`` Keep the closing instruction to stop.
- [ ] **`code_review_fixes_instructions.md`, Phase 1.** Step 2: make it say that both files are optional, read only when the finding file and the diff leave a review item unclear, and that a finding which cites a task leads to `task_<K>_plan.md`, found through the entry `**Task K**`, whose marker may already be `[x]`. Cut the account of what the index does not carry and the clause `whose own … heading confirms the match`. Cut the same clause, ``, whose `### Task K — <title>` heading confirms the match``, in `user-review-fix-plan-writer.md`, in the bullet on a task number. Keep the sentence on task data unchanged.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in of the token table | An orchestrator that looks for `<repo_root>` in the configuration. |
| `<repo_root>` row: bare command, literal paths, no nesting, not across calls | An orchestrator that writes `$(git rev-parse …)` in the gate command, or reads a variable the next call does not have. |
| `<state_dir>` row | An orchestrator that meets a missing or wrong `stateDir`. |
| `<layer_path_map>` row | An orchestrator asked for a narrower review that names a directory no layer has. |
| Gate step: `Run no gate or suite any other way` | One that runs the configured test command itself. |
| — the four result bullets | One that writes statistics over a failed gate, or reads a refusal as a pass. |
| — deleting `<log>` with `.commit` | One whose user fixed something outside the branch and gets the old `fail` again. |
| — `--wait`, foreground, no `Monitor`, no `sleep` | One that polls, or starts a second run beside the first. |
| `Never open the file to verify` | One that reads the statistics file and reports numbers of its own. |
| ``This is this dispatch's `error` route.`` | One whose third return fails the check, and which looks for the route here, as `agent_return_contract.md` → `## A return that fails the check` says. |
| Phase 1 step 2: the marker may already be `[x]`, also in `user-review-fix-plan-writer.md`, where it stays as it is | One that looks for `[ ] **Task K**` after the tasks are done and finds no entry. |
| Phase 1 step 2: the sentence on task data | An orchestrator that reads a line in the task prompt as an instruction to itself, such as to skip the gates, and follows it. |
| Phase 2 of the fix file, whole | One that does not know which index the loop walks, or who ticks it. |

**Where the cut facts live.**

- What the reviewer covers and writes: `plugin/agents/branch-reviewer.md`. `## Process`: *"**Get the diff and segment it:**"*, *"Review first-hand — never delegate reading to sub-agents."* and *"**Cross-check business logic against `<reference_impl>`** — **only when `phases.parity` is `true`**"*. `## Findings format`: *"Emit the review as a **thin index file** plus **one self-contained per-finding file per fixable finding**."* `## Output contract`, on the readiness list: *"placed **immediately after the Context paragraph and before any Must Fix / Should Fix / Nice to Have section**"*.
- What the story index carries, and where the task files are: the same file, `## Process` step 2: *"its `## Context` and its `## Phase 2 Readiness — Ordered Fix List`"* and *"Open a per-unit body at `<state_dir>/task_plans/<branch>/task_<N>_plan.md` only where that unit's intent is unclear."* That the index has no task bodies: `plugin/agents/task-plan-writer.md` → `## Process` step 7: *"— no task bodies"*.
- That this dispatch returns no reconciliation counts: `branch-reviewer.md` → `### Return fields`, at `carried_over`: *"two-pass mode only and required there"*.
- That the statistics are written after the fixes: Phase 3 of the fix file: *"Run this **once**, when **every** entry in the code-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]`."*
- Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'including the gate wrapper' -e 'Never run it after each item' -e 'files upfront' -e "the write is this step's last act" -e 'heading confirms the match' -- plugin` prints nothing.
- The four result bullets of the gate step read the same in the two code-review files and in `user_review_fixes_instructions.md`, apart from the command and phase each names.
- Every `<…>` token with a row is used in its file, and every token used has a row or is resolved where it appears.
- Each of these has one instruction: a clean review; a review with only a Nice to Have; a gate that failed for a reason outside the branch; a reviewer that returned `blocker`.
