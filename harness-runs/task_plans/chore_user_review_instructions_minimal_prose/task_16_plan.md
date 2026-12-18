### Task 16 — State in the shipped UI-test README why an augment is not re-graded

**Goal:** `init` writes this README into every adopting repository, and it sends its reader to the fixes core's `### QA.0` for a reason. Task 11 cuts that reason from the section, so the README gives it itself.

**Where this task stops.** It changes one sentence in one template. Task 11 edits `plugin/instructions/user_review_fixes_instructions_core.md`; do not edit it here.

### Targets

- `cli/templates/state-dir/ui_test_plans/README.md`

**Work:**

- [ ] In the second paragraph, replace the sentence opening `A fix round's augment is not re-graded;` and ending `states why.` with: `A fix round's augment is not re-graded: its only new input is a fix plan that already passed its gates, and the tester agent runs the augmented tests at once.` Change nothing else, and do not point to `docs/instruction-files.md`, which an adopter does not receive.

**Verification:**

- `git grep -n -F -e 'states why. The tester agent' -- cli/templates` prints nothing.
- `git diff HEAD -- cli/templates/state-dir/ui_test_plans/README.md` shows that one sentence changed and nothing else.
- No test pins the sentence, and this task adds none: it changes prose in a template that `init` copies as it is.
