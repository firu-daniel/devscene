### Task 16 — Update the text an adopter receives about a driven round

**Goal:** Make the text the CLI ships say that the run driver plans a round's fixes, and that the engine session takes over at implementing them.

**Depends on:** Task 2, which ships `flows/user_review_fix_planning.graph.json`, read by the run driver alone; Task 6, which writes `<state_dir>/plan_revisions/<branch>/fix_plan_<N>_answers.md`; Task 10, which makes the driver write the ledger entries `R1` and `R2` of a driven round.

### Targets

- `cli/src/config/model.ts`
- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/plan_revisions/README.md`

**Work:**

- [ ] `model.ts`: in the `scriptDrivenPlanning` doc comment, a round's start and its fix planning (the plan, its reviews and their commits) are the driver's, and everything from implementing the fixes on is the engine session's. Correct the one-line question above `scriptDrivenPlanningEnabled` the same way. Task 17 words the schema's description to match.
- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: add the new graph wherever the setup graphs are listed, as the one that plans a round's fixes, read by the run driver only.
- [ ] `flow_progress/README.md`: on a driven round the run driver also flips the fix-planning entries.
- [ ] `plan_revisions/README.md`: add `<branch>/fix_plan_<N>_answers.md`. The run driver writes one line each time a person's answers go into the fix plan of user-review round `<N>`: the review round they go into, and the question files. The five-round limit counts from the last line, and an answer listed there is not applied again.

**Verification:**

- `git diff cli/src/config/model.ts` shows comment lines only.
- Each README names the new graph or file under the name the code gives it.
- The tree guards `devscene.config.json` → `treeGuards` selects for the changed files pass.
