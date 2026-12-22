### Task 5 — State the driver's `R5c` flip in the ledger document and the flow document

**Goal:** Make the canonical ledger document and the plugin's flow document say that the run driver resolves a round's clarification-digest entry, `R5c`, when it ran the step, and that the engine session flips it otherwise.

**The facts to state.** On a round the run driver started, the driver walks `flows/user_review_clarification_digest.graph.json` after the round's observations. It adds a block for each question of the branch that has none and commits the digest with `R5c` ticked. It ticks `R5c` alone when there is nothing to add, or when the write or the commit failed. The engine session then starts at the ledger's first open entry.

**Where this task stops.** The round template in §1.3, the resolution rule in §1.2, the fork table in §1.5 and the completion check in §1.8 do not change.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **§1.3, A round the run driver started.** After the `R5o` sentence, add one of the same form: `R5c` is `[x]` when the driver ran the round's clarification-digest step; otherwise it is `[ ]`, and the session's own Phase D flips it.
- [ ] **§1.5, the sentence listing what the run driver flips.** Add that it flips `R5c` when it ran the round's clarification-digest step, moving the closing *"and"*.
- [ ] **`AUTONOMOUS_FLOW.md`, the *"Unattended hands-on-review entry point"* row.** After the `user_review_improvement_observations` walk, add the `flows/user_review_clarification_digest.graph.json` walk with the facts above, before the clause on where the engine session starts.
- [ ] **`AUTONOMOUS_FLOW.md`, `## Clarification digest`, first paragraph.** The sentence on the script-driven path covers both flows: the driver commits the digest with `Dc` ticked on a task run and `R5c` on a user-review round, and ticks that entry alone when no question lacks a block, or when the write or the commit failed.

**Verification:**

- `git grep -n "user_review_clarification_digest" -- plugin/docs/AUTONOMOUS_FLOW.md` prints one line.
- `git diff` on `autonomous_pause_and_ledger.md` touches no line of the fenced templates in §1.3.
- The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match the targets pass, each through `npm test --workspace cli -- <its test value>`.
