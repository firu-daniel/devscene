### Task 18 — Give the session the round's end instead of its last steps

**Goal:** The command and the session's part of a typed round go from the first call to the end shown to the user, with the interactive tests as the one step the session carries out itself.

**Depends on:**

- Tasks 4 and 5: `action: done` has `next: R4`, or no `next:` once the round is over. `summary:` then names the file whose `## User-review round <n>` section is the ledger's round's. A `note:` says `the run was already finished` for a round that was, and `the review file <path> waits: type <command> to start its round` when a newer one is there. The section's lines are also printed as `note:` lines in the call that wrote it, so they are there when its commit was refused.
- Task 19, later: the session writes `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md` before it flips `R4`. This task has it shown.

**The form to follow** is step 4 of `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## The session's part`.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command: everything but the interactive tests is the flow host's. Step 6 is for `next: R4` alone, and after the flip of `R4` the session goes back to step 5 at once. The bullet and the step on what came after the observations go.
- [ ] The session's part, step 3: `next: R4` is the one hand-over. The lists of `note:` lines shown there move to the round's end.
- [ ] Step 4, the round's end, in this order: that it was already finished, when this session's first call ended there and says so; the round's section, word for word, from the file `summary:` names, or without that line from the `note:` lines of the call that wrote it, saying that it is not committed, or, where neither has it, that the branch holds no committed section of this round; each `note:` line of this session's calls that says the documentation phase, the statistics, the observations or the notes, the digest or the summary failed, was not made, written, taken over, committed, pushed or put back, with the present exceptions kept; the report file of round `<n>`, whole, where there is one; the waiting review file; the optional next round.
- [ ] The optional next round is the text of the `<next_step_note>` row in `plugin/instructions/user_review_fixes_instructions_autonomous.md`, worded for a round that was typed: the user drops new observations with `/devscene:branch-user-review <branch>: <observations>` and types this command again. The session never starts it itself.
- [ ] Title and opening of the session's part: it covers the whole round less the interactive tests. `<n>` is taken from the ledger's first line, as now.

**Verification:**

- A session that reads both files knows what to do for every action `terminal_walk.md` lists and for a round finished by an earlier session or a headless run.
- `git grep -nE "R5c|R5o|clarification digest, the completion|Phase D from" -- plugin/commands/branch-start-user-review-fix-autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`: no hit gives the session a step after `R4`.
- Every sentence left tells the session what to do or gives a fact it needs for that.
