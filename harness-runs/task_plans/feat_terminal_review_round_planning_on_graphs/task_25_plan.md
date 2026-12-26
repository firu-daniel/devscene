### Task 25 — Cut the round's command and fix-plan file to the session's part

**Goal:** `/devscene:branch-start-user-review-fix-autonomous` starts the flow host's walk, acts on what it prints, and goes on with the fixes in the same session once the fix plan is committed.

**Depends on:**

- Task 9 and Task 18: `bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine user_review --branch <branch> --plugin-dir <plugin_root>`, whose `action: done` prints `next: <entry>`, or `summary: <path>` and no `next:` when the round is finished.
- Task 23: the fixes half needs nothing from the sections removed here. Task 24: no other file cites them.

### Targets

- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] The command's steps, spelled as `plugin/commands/branch-start-plan-autonomous.md` spells its own: the checkout root and `$APP_ROOT`; the branch, with a stop when none is checked out; `<MAIN_REPO>`; `<plugin_root>`; the fix-plan file's part; then the fixes fork, from the entry `next:` named. The kill switch, the review-file check, the screen, the tree check and the planning digest go, with the `## Resolved values` rows and binding names the body no longer uses. The hard boundary stays.
- [ ] The command's `## Retaining improvement observations` keeps its two passages and its note-only rule, read before the fixes start. It holds from the hand-off on: the flow host records what went wrong before it.
- [ ] The fix-plan file becomes the session's part, as `task_plan_writing_instructions_autonomous.md` → `## The session's part` is for a task run: the first command as one fenced literal line; act on each action as `terminal_walk.md` states; on `next:`, resolve `<fix_plan_path>` and `<fix_finding_dir>` from the round in the ledger's first line and go straight on with no gate and no question; with no `next:`, tell the user that the round is finished and show its `## User-review round <n>` section. An agent's return is the flow host's to read, and nothing is added to a prompt.
- [ ] That file loses its bindings, Overrides 2 to 6, the safety scaffolding, the policy pointer and `## What this file does NOT redefine`. The `<MAIN_REPO>` row stays word for word.
- [ ] `terminal_walk.md`: after `action: done` with a `next:` line, edit, commit and push only as the citing flow states from that entry on, since a round's session goes on through more than one entry. On `unsafe`, only an edit of the files `go_on:` names helps.

**Verification:**

- `git grep -nE "Override [2-6]" -- plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md plugin/commands/branch-start-user-review-fix-autonomous.md` has no hit.
- Every removed step is one the graphs or the flow host take, or stands in the fixes fork.
- The first command holds no `$`, stands alone in its block, and names the main checkout's copy.
- `terminal_walk.md` still holds for a task run and a docs catalog run.

**Deviations from plan:**

- **Assumption:** the command's fixes step also says what to do when the fixes fork returns because an entry before `R3` is open: go back to the flow host's step and issue the first command again. Task 23 has the fork return to its calling command there, and no step received it. Reversible: one sentence.
- `claude plugin validate --strict plugin` was refused by the permission layer and did not run. That the manifest still validates rests on reading: this task changes one command's body and two instruction files, and no manifest or frontmatter.
