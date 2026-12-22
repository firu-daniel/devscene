### Task 2 — Say in the CLI's descriptions that the driver writes a round's clarification digest

**Goal:** Make the package README, the shipped scripts README, the two state-directory READMEs and the config model's doc comment say that the run driver writes a user-review round's clarification digest, and that the engine session then takes over at the round's last entry.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/user_review_clarification_digest.graph.json`.

**The facts to state.** With `execution.scriptDrivenPlanning` on, after the round's observations entry `R5o`, the driver adds a block for each question file of the branch that has none, commits the digest with the round's digest entry `R5c` ticked, or ticks `R5c` alone when there is nothing to add or the write or commit failed, with the cause logged. The engine session takes over at `R5d` while that is open, at `RG` when the gate launcher answered `in-session`, and otherwise at the round's last entry, `R5`, the completion check and the Done summary.

**Where this task stops.** The schema's description and `docs/config.md` are Task 15's and say the same in the same order. The self-adopted copies under `harness-runs/` and `scripts/` are re-rendered after the merge and are not edited.

### Targets

- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/clarification_digests/README.md`
- `cli/src/config/model.ts`

**Work:**

- [ ] **The two graph lists.** In `cli/README.md` and `cli/templates/scripts/README.md`, after the `user_review_improvement_observations.graph.json` item, add `user_review_clarification_digest.graph.json`, *"which adds that round's clarification digest blocks and commits them"*, in each list's own spelling (`flows/` prefix or none), moving the closing *"and"*. In the scripts README *"all eight read by the run driver only"* becomes *"all nine read by the run driver only"*.
- [ ] **`flow_progress/README.md`.** The sentence listing the entries the driver flips on a round gains the digest entry, `R5c`, *"when it ran the round's clarification-digest step"*. The sentence saying where the engine session continues after the gates passed now reads: at the round's docs entry, `R5d`, while it is open, and at its last entry, `R5`, after the driver's statistics, observations and clarification digest. The `RG` case stays.
- [ ] **`clarification_digests/README.md`.** In the paragraph opening *"Each block is written at the end of the run"*, the engine session writes the blocks on a run or a round without the driver, or when the session finds the step still open; *"and in a hands-on-review fix round"* goes. The rest of the file stays.
- [ ] **`cli/src/config/model.ts`** → the doc comment of `ExecutionConfig.scriptDrivenPlanning`. After the clause on the round's closing improvement observations, add *"and then its clarification digest (a block for each question of the branch that has none, committed with the round's `R5c` tick, or `R5c` ticked alone when there is nothing to add or, with the cause logged, when the write or commit failed)"*; and *"at its clarification digest otherwise"* becomes *"at its last entry, `R5`, otherwise"*.

**Deviations from plan:** `cli/README.md` also counts the graphs only the run driver walks, which the Work bullet does not mention; *"eight graphs"* became *"nine graphs"*, matching the list.

**Verification:**

- `git diff` on `cli/src/config/model.ts` changes the doc comment alone.
- `git grep -n "clarification digest otherwise" -- cli` prints nothing.
- `git grep -l "user_review_clarification_digest" -- cli/README.md cli/templates/scripts/README.md` prints both files.
