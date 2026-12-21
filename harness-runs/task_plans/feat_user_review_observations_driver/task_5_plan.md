### Task 5 — State the driver's `R5o` flip in the ledger document and the flow document

**Goal:** Make the canonical ledger document and the plugin's flow document say that, on a round the run driver started, the driver writes and commits the round's closing observations with `R5o` ticked after its statistics, and the engine session starts at the next open entry.

**Depends on:** Task 1, the graph `flows/user_review_improvement_observations.graph.json` in `<scripts_dir>`. The driver walks it once `R5s` is resolved; `write` adds the round's closing observations under the round's label, `commit` commits the file with `R5o` ticked, `tick` ticks `R5o` alone when that commit did not land.

**Where this task stops.** The fork's Override I is Task 4's and the observations module Task 3's. The ledger template lines and §1.2's resolution rule for `R5o` do not change. This file's reader is the engine session; the agent-file rule binds `autonomous_pause_and_ledger.md`: carry only what that session does differently.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **§1.3, **A round the run driver started**.** After *"`R5s` is `[x]` when the driver updated the round's statistics; otherwise it is `[ ]`, and the session's own Phase D flips it."*, add: `R5o` is `[x]` when the driver wrote the round's closing observations; otherwise it is `[ ]`, and the session's own Phase D flips it.
- [ ] **§1.5, the paragraph opening *"The run driver flips `Dd`, `Ds`, `Do` and `Dc`"*.** After *"and flips `R5s` when it updated the round's branch statistics"*, add that it flips `R5o` when it wrote the round's closing observations, keeping the sentence's form.
- [ ] **`plugin/docs/AUTONOMOUS_FLOW.md` → the *"Unattended hands-on-review entry point"* row.** After the clause on `flows/user_review_branch_statistics.graph.json`, add: then walks `flows/user_review_improvement_observations.graph.json`, which writes the round's closing observations, counted from committed files by a script, under the round's label and commits them with `R5o` ticked, or ticks `R5o` alone when that commit does not land. The rest of the row, which says where the engine session starts, stays.

**Verification:**

- `git grep -n "R5o" -- plugin/instructions/autonomous_pause_and_ledger.md` prints the §1.3 and §1.5 sentences beside the lines it printed before.
- `git grep -n "user_review_improvement_observations" -- plugin/docs/AUTONOMOUS_FLOW.md` prints the row.
- `git diff -- plugin/instructions/autonomous_pause_and_ledger.md` changes no line of the §1.3 template blocks.
