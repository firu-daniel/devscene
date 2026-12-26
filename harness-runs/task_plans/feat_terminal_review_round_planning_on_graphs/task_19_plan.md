### Task 19 — Let the plugin corpus checks admit the cut round instructions

**Goal:** Four suites pin text in the plugin that Tasks 23 to 26 move or remove. Make them hold before and after those tasks, so that each passes them at its own commit.

**What moves.** `user_review_fix_plan_writing_instructions_autonomous.md` loses `## Override 2 — resumability` and its citation of `untrusted_input.md` → `## The markers`. `user_review_fixes_instructions_autonomous.md` keeps its sentence that forbids opening a Phase G answer. The command `branch-start-user-review-fix-autonomous.md` spells the main-checkout clause once instead of twice. `prompt_injection_screen.md` loses its steps, and with them its `<MAIN_REPO>` row and its citation of `agent_return_contract.md`. Task 29 corrects the lists in `docs/instruction-files.md`, in a later commit.

**Where this task stops.** It edits no plugin file and no document.

### Targets

- `cli/test/run-gates-park-answer.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`
- `cli/test/main-repo-resolution-corpus.test.mjs`
- `cli/test/agent-return-schemas.test.mjs`

**Work:**

- [ ] `run-gates-park-answer.test.mjs`, case (g): the fix-plan file owes the no-read sentence only while it has the `## Override 2 — resumability` heading. The fixes fork stays required. Add literal cases for a file with the heading and no sentence, which fails, and one without the heading, which passes.
- [ ] `untrusted-input-corpus.test.mjs`: the fix-plan file joins the optional citers of the markers section, at most one citation, in the corpus case and in the roster check. Each optional file is judged alone. Every other file stays exact.
- [ ] `main-repo-resolution-corpus.test.mjs`: the command's count of the clause may be `1` or `2`, and `prompt_injection_screen.md` may lack the inherited row, at most one. Update the header where it says what the counts mean.
- [ ] `agent-return-schemas.test.mjs`: the roster check of `agent_return_contract.md` lets `prompt_injection_screen.md` be listed without naming the module. Every other file stays exact.
- [ ] Each tolerance names the task that uses it in one comment, and has literal cases for both states and for a second file, which is refused.

**Verification:**

- The four files pass on the tree this task leaves, where the plugin still has all its sections.
- The new literal cases cover the tree after Tasks 23 to 26 and 29, with the breaking input held as data. No file is planted in the checkout.
