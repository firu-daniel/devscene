### Task 5 — Bring the fix-plan core's opening, tables and steps 1 to 6 to the bar

**Goal:** Cut the description of the two gates, the paragraphs about how the binding table is built, and the second statements of a rule, from the first half of `user_review_fix_plan_writing_instructions_core.md`.

**Depends on:** Task 2, which edited the `## Convergence` section and closing list of both targets. Task 6 owns `## Flow` from step 7 on, `## Convergence` and `## Context discipline`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; every step number; the label `**The round counters.**`; the `ls … | grep -E` line; the paths in step 3's table; the fenced writer prompt; the citation of `untrusted_input.md` → `## The markers`.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`, for its copies of two sentences

**Work:**

- [ ] **Opening.** Make the first paragraph: ``You are the **orchestrator** for a branch's user-review fix-plan writing phase. Dispatch the `user-review-fix-plan-writer`, put its plan through the two plan-review gates, and hand the converged plan off. Do not draft, review or edit the fix plan yourself.`` Cut the second paragraph, which describes what each gate catches. Keep the blockquote.
- [ ] **Tables.**
  - Cut the `<app_dir>` row. Cut the `<parity_vocabulary>` / `<reference_impl>` row and, in step 7's first sentence, the words `<parity_vocabulary>` that are its last use.
  - `<escalate>`: end the meaning at `an **agent/flow blocker**.` `<terminal_handoff>`: reduce `Used at` to ``` `## Flow` step 4's **stop** outcome; `## Convergence`; step 11 ```.
  - Cut the `<app_root>` row, and both paragraphs under the table: the one opening `**`<app_root>` is declared here` and the one opening `Every **other** `<…>` name`. The lead-in above the first table already says that path placeholders resolve from steps 1 to 3. In `task_plan_writing_instructions_core.md`, cut the matching paragraph under its binding table, opening `` `<branch>` and `<prompt_path>` resolve from ``: its lead-in and its closing list both say it.
- [ ] **`## Flow` preamble.** Cut the paragraphs opening `**Safety scaffolding is your fork's to state` and `**Step numbers are stable`. Make the dispatch paragraph: ``**Dispatch composition.** Every prompt you send is exactly the block its step defines, plus at most the sanctioned `context_notes:` line. What may go in it, and the record you owe for anything you added, are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md`: **read that file once at session start; it binds every dispatch you make.**``
- [ ] **Steps 2 to 4.** Step 3: cut the last sentence, on what the writer produces; step 5 says that you pass the index path alone and the writer derives the folder. Step 4: cut ` — this core supplies no default`, and the same words at the end of `task_plan_writing_instructions_core.md` → `## Setup (once per session)` step 5. Change nothing else here.
- [ ] **Steps 5 and 6.** In **The round counters.**, keep what each counter names, when `cap_base` is set, that `fix_round − cap_base` alone drives the cap and `<review_mode>`, and that it is never derived from round files. Step 6: change nothing.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The fork blockquote | An orchestrator that opened the core alone. |
| `An unbound binding is a stop condition` | An orchestrator that invents a value for a missing binding. |
| `<repo_root>` binding row | An orchestrator whose shell is in a subfolder, which would write a review path there. |
| `<ask>` row: an answer can bring the flow back | An orchestrator that ends the flow on a writer's question. |
| Step 2: the latest round, the stricter pattern | An orchestrator that plans an old round, or takes a fix plan for a review. |
| Step 4: never overwrite, the three outcomes, do not pick one | An orchestrator that rewrites a plan the user has already changed. |
| Step 6: the three routes, questions verbatim, the markers | An orchestrator that answers for the user, rewords a question, or passes an answer on as an instruction. |

**Where the cut facts live.** What each gate looks for: `plugin/agents/business-parity-reviewer.md` and `plugin/agents/architecture-reviewer.md`. Why step numbers are fixed, why steps 1 to 3 act as the Setup, and why the family binds no `<app_root>`: `docs/instruction-files.md` section 7. How bindings and placeholders differ: `mode_contract.md`. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'this core supplies no default' -e 'an unresolved one means you have not read it' -- plugin` prints nothing.
- A search of the fix-plan core for `<app_root>`, `<app_dir>`, `<parity_vocabulary>` and `<reference_impl>` prints nothing.
- Each token left in the first table is used in the body, and each binding left in the second is used at the step its row names.
- The fenced prompt and the `ls` line are unchanged in `git diff HEAD`.
