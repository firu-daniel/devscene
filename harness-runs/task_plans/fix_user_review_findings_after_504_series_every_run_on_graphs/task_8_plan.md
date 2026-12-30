### Task 8 — Tell the user to push a workflow change before answering

**Goal:** `/devscene:branch-answer` tells the user, for a run parked on a planned workflow change, to commit that change on the branch and push it, and sends the answer only once they have. The two terminal flows stop showing the same change twice.

**Depends on:** Task 2. A park's question file for a workflow park point now quotes a blocker opening `workflow park point: `, shows the task file's `### Workflow change (applied by hand)` section word for word, says where to commit and push it, and asks `## Q1 — Is this workflow change committed and pushed on <branch>?`.

**Why the command needs its own step.** The user types the answer before the command shows the question. An answer sent before the push only makes the run look, find nothing and park again.

### Targets

- `plugin/commands/branch-answer.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `branch-answer.md`, step 5: when a question file about to be answered quotes a blocker that opens `` `workflow park point: ` ``, tell the user, after showing the file, to commit the change it states on `<branch>`, on top of its tip, and push it, in `<worktree>`. Then ask via `AskUserQuestion` whether that push has landed. On yes, go on to step 6. On no, or when the question is declined, write no answer, say that the run stays parked until the change is pushed and answered, and stop.
- [ ] Step 8, sub-step 2: the same for a run on GitHub, by reference to step 5, with two differences. The commit and push are made in any checkout that is up to date with the remote branch, and *no* sends nothing and ends through the scratch sequence's `discard`.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`, the last bullet: the question now shows the change, so drop the instruction to also show the section. Keep, for a question quoting a blocker that opens `` `workflow park point: ` ``, that the session tells the user to commit the change stated under `### Workflow change (applied by hand)` on `<branch>`, on top of its tip in this checkout, to push it by hand, and to answer only then, since an answer alone changes nothing.
- [ ] `user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`, the last bullet: the same edit, in the same words.

**Deviations from plan:**

- `branch-answer.md`, closing paragraph: "writes one answer file" now reads "writes at most one answer file", because step 5 can now end with no answer written. The plan did not name this line.

**Verification:**

- `grep -c "workflow park point: " plugin/commands/branch-answer.md plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` names no file with none, and `### Workflow change (applied by hand)` stands in both instruction files.
- `diff` of the two bullets, read side by side, shows no difference in wording.
- Reading `branch-answer.md` alone, a local and a GitHub park of this kind each end with nothing sent when the user says the change is not pushed, and every other park is answered as before, with no question added.
