### Task 1 — Add the user-review notes to `docs/instruction-files.md`

**Goal:** Give the maintainer notes that later tasks cut from the user-review instruction files a home first, so that no commit loses one.

**Where this task stops.** It only adds text. Sentences elsewhere in this document that later tasks make untrue are Task 15's, which runs after them. Do not edit a plugin file here.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] Add a section `## 7. The user-review families` at the end of the document, after a `---` line, in the voice of the sections above it: short bullets, each opening on a bold phrase, for a maintainer editing these files. In the `**What it owns.**` paragraph at the top, add the user-review families to the list of design notes.
- [ ] Under `### The fix-plan loop`, state these facts:
  - **Step numbers are cited from outside.** Commands and agent definitions name steps of `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Flow` by number. Steps 9 and 10 are the fork's hand-off. Never renumber a step or reuse 9 or 10.
  - **There is no `## Setup`.** `## Flow` steps 1 to 3 are this family's Setup for resolving path placeholders, so the autonomous fork resets the dispatch counter itself.
  - **The counter reset matters.** Without it a reused run copy still holds the count of an earlier implementation phase, which has a much larger cap, and the first fix-plan dispatch would trip this loop's cap.
  - **How the cap of 24 is sized.** One initial write plus five rounds of three dispatches (the writer and both gates) is 16. The rest covers clarification re-dispatches and refused round files.
  - **The family binds no `<app_root>`.** No step of the fix-plan core resolves a path against the app's directory.
  - **The lessons ledger has its own commit point.** The writer appends to `lessons.md` and commits nothing. An uncommitted ledger would go into the first fix commit, and a park after the write would leave a modified tracked file that stops the resumed run at its launch check. Override 5 is the one owner, so Override 3 does not repeat the path.
- [ ] Under `### The fixes loop`, state these facts:
  - **Phase QA is the orchestration core's Phase E, cited and not copied.** Only the starting round and the plan augment differ.
  - **QA.0 always dispatches the plan writer,** because a user review can introduce UI on a branch that had none.
  - **The augmented plan gets no second review.** Its only new input is a fix plan that already passed the gates. `ui-tests-plan-reviewer` grades against the task prompt, the story index and the per-task files, so it would grade the augment against the wrong requirement. A review loop would also add a findings folder, a commit point and more dispatches. A wrong test is still caught when QA runs it.
  - **The augment is committed before anything else acts on the return,** because a park commits nothing and the resumed command stops on a modified tracked file.
  - **The fork's override letters match the orchestration fork's,** so some letters are missing. Per-unit review is on here, so there is no Override F.

**Verification:**

- Each fact above is in the new section, once.
- `git diff HEAD -- docs/instruction-files.md` shows only added lines, apart from the `**What it owns.**` paragraph.
- Each path the section names exists.

**Deviations from plan:**

- The plan says the fixes fork's override letters match the orchestration fork's. `L` does not: it is the UI-test plan augment commit in `user_review_fixes_instructions_autonomous.md` and the run summary file in `plan_orchestration_instructions_autonomous.md`. The bullet states that exception.
