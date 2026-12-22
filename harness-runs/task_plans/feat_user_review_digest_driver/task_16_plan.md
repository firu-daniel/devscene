### Task 16 — Say in the watcher, remote-execution and instruction-file documents that the driver writes a round's digest

**Goal:** Make the three operator and maintainer documents describe the round's digest step on the driver, and where the engine session takes over.

**Depends on:**

- Task 1: `flows/user_review_clarification_digest.graph.json`, nodes `write`, `commit`, `tick` and the terminal `digest_end`.
- Task 4: `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override J skips itself when `R5c` is resolved, and its **D.2 Done summary.** rule counts the driver's blocks by their bare `## question_<n>` heading.
- Task 11: the row is the `user_review` engine's seventh, owns `R5c`, narrates `[rounddigest-drive] `, and the drive hands off at `R5` after it.

**The facts to state.** No agent session runs. A block is added for each question file of the branch, archived or not, answered or not, whose number has none; blocks already there are left as they are. The file is committed with `R5c` ticked as `chore: Record clarification digest for <branch>`. With nothing to add, or when the write or the commit failed, which is logged, `R5c` is ticked alone as `chore: Flow progress R5c for <branch>`. A launch does not park on a digest an unfinished step left modified, so a person's own uncommitted edit of the digest at that point is committed with the step; at any other point a modified digest parks the launch.

This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] **`docs/watcher.md`, the flows table.** Directly after the `flows/user_review_improvement_observations.graph.json` row, a row for the new graph in the same form, naming it the seventh phase row, owning `R5c`.
- [ ] **`docs/watcher.md`, the round sequence.** Step 7 ends by going on to the round's digest instead of handing off at `R5c`. A new step 8, **The driver writes the round's clarification digest.**, states the facts above and the hand-off at `R5`. The engine-session step becomes 9, its entry after the driver's closing steps `R5`, and the `next: done` step 10. The paragraph after the list names `test_user_review_observations_drive.py`, `test_user_review_observations_interruptions.py`, `test_user_review_digest_drive.py` and `test_user_review_digest_interruptions.py`, and the sections `### A user-review round's closing entries`, `### A user-review round's closing observations` and `### A user-review round's clarification digest`. Any reference in the file to a renumbered step is corrected.
- [ ] **`docs/remote-execution.md` → The walker state.** The list of a user-review round's walks gains the clarification-digest walk, under `user_review_clarification_digest/`.
- [ ] **`docs/instruction-files.md` → the bullet opening *"With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 and its observations step."*** Its lead names the digest step too. It says that the driver then adds the digest's blocks and resolves `R5c`, that the engine session runs the round's closing steps from `R5`, and that Override J skips itself when `R5c` is resolved. A change to the bare heading of a driver block is also an edit to `devscene-flow-host/src/devscene_flow_host/host/digest_templates/block.md` and to Override J's counting rule.

**Verification:**

- `git grep -n -F "hands off at \`R5c\`" -- docs/watcher.md docs/instruction-files.md` prints nothing.
- `git grep -l "user_review_clarification_digest" -- docs/watcher.md docs/remote-execution.md` prints both files.
- The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match the targets pass, each through `npm test --workspace cli -- <its test value>`.
