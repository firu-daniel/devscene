### Task 4 — Bring the supervised fixes file to the bar, with its sibling files' copies

**Goal:** Reduce `user_review_fixes_instructions.md` to what a supervised session does, and make the same cut in the files that carry a copy of the same block.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**How to edit.** Make the edits below and no other. Short names, all under `plugin/instructions/`: **FS** `user_review_fixes_instructions.md`, **RF** `code_review_fixes_instructions.md`, **RV** `code_review_instructions.md`, **OS** `plan_orchestration_instructions.md`. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**. No test pins these phrases; if you find one that does, return a `blocker` naming it.

### Targets

- FS, RF, RV, OS
- For one table row: `plugin/instructions/user_review_fix_plan_writing_instructions.md`, `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`, `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`

**Work:**

- [ ] **Openings and one row.**
  - Replace the opening blockquote with a title line: in FS `# Supervised user-review fixes`, in OS `# Supervised item loop`.
  - In the three forks' `<repo_root>` **binding** row, cut the sentence opening `On a main-repo run that is the main checkout`. Keep the sentence before it. Leave any sentence after it to the task that owns the file.
- [ ] **Phases 1 and 2.**
  - Phase 1 item 1, FS and RF: cut the list of what the index carries. Keep which index to read, where each finding's file is, the round suffix on the folder, and to read only the one for the item in hand.
  - Phase 1 item 2, FS only: ``**Do not read** the task prompt, the story plan, the user-review file or any code-review file. The fix plan is self-contained.``
  - Phase 2, FS and RF: keep the pointer, which index is the iteration source, and which file is the detail file. Replace the parenthesis about the committing role with ``flip each entry to `[x]` yourself, at that loop's step 6``. In FS, also cut `same mechanism as the code-review fixes flow`.
- [ ] **When Phase 3 runs, FS and RF.** Keep: run it once, when every entry in the index's readiness list is `[x]`, and never after each item. Cut the reason about rewriting the file and the parenthesis about the writer overwriting it.
- [ ] **The gate run, FS, RF and RV.** Make the same edits in all three; keep each file's own label, command name and step numbers.
  - Opening: replace everything from `because the implementers` to `is the one that counts.` with nothing, so that the item reads `**Run the gates.**` and goes on to the label (FS) or the command. Keep the citation of `unit_loop_core.md` → `## The test-run rule` as ``Run no gate or suite any other way (`…` → `## The test-run rule`).``
  - `fail <log>` route: cut the clause about what the log's per-gate sections show.
  - `pending` route: ``The command prints `pending` at once, or the verdict of a finished run of the same label. After each `pending`, re-issue it with `--wait` before the label, as a plain foreground command, until it prints the verdict line. Never stop or re-launch a run in flight. No `Monitor` and no `sleep`. A `--wait` refusal is the no-line case.``
- [ ] **The statistics dispatch.** In FS, cut the paragraph between the prompt and `Read its return`, and the reason in the lead sentence. In RF, cut the sentence that repeats which prompt to use and who counts, and the file's closing paragraph about the clean-pass counterpart. In RV, cut the sentence that repeats which prompt to use and who counts. Keep both return routes in all three.

**Shared text that stays, and who needs it.** Make no other change to it.

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in and token rows | A supervised session that cannot tell where a `<…>` name resolves, or whose configuration omits `stateDir`. |
| `<repo_root>` row: bare command, no nesting, not across calls | A session that reads a shell variable the next call does not have. |
| Read only the one item's file | A session that reads every finding and fills its context. |
| `task_plan_implementation_instructions.md`, Phase 1 item 1: the two index sections it names. Not a target. | A session that opens the story index without its `## Context`: those are the sections to read, not a list of what the index holds. |
| `pass`, `fail`, no-line and `pending` routes | A session that writes statistics over a failing branch, or waits on a run that never started. |
| The `.commit` file sentence | A session whose user cleared the cause outside the branch and gets the same `fail` back. |
| The `written` route: relay, never open the file | A session that opens the file to check it. |
| The `not_written` route, with `error` route and `not a blocker` | A session that invents a figure, or stops the flow. `agent_return_contract.md` sends a third failing return to the route of that name. |

**Where the cut facts live.** Which files are supervised item loops and not cores: `docs/instruction-files.md` → `### Files that declare bindings`, and `mode_contract.md` → `## Which files use this`. Who flips a marker in which flow: `docs/instruction-files.md` section 3 and each flow's own step. Why units run no suite: `unit_loop_core.md` → `## The test-run rule`. How a finished run is reused: the header of `cli/templates/scripts/run-test-suite.sh`. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'because the implementers this' -e 'always belongs to the committing role' -e 'NOT the shared core' -e 'Guard it on the full list being' -e 'The index carries the Context paragraph' -e 'On a main-repo run that is the main checkout' -- plugin` prints nothing.
- The `pending` route reads the same in FS, RF and RV.
- FS still names its label `review_<n>_supervised` and how `<n>` is found, and the update prompt is unchanged.

**Deviations from plan:**

- FS Phase 1 item 1 also loses the parenthesis `(substituted for <branch>_fix_plan*.md references throughout this file)`. The Phase 3 cut removed the file's only other use of that pattern, and `plugin/commands/branch-implement-user-review.md` step 4 states the substitution.
- **Assumption:** the kept `## The test-run rule` sentence sits directly after `**Run the gates.**`, ahead of the label or command, in FS, RF and RV — the plan gives its wording and not its place, and moving it is a one-line edit.
