### Task 3 — Say in the CLI's descriptions that the driver finishes a round

**Goal:** Make the package README, the shipped scripts README, the ledger's state-directory README, the config model's doc comment and `run-summary.sh`'s header say that the run driver finishes a user-review round, and when an engine session still takes over.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/user_review_run_complete.graph.json`.

**The facts to state.** With `execution.scriptDrivenPlanning` on, after the round's digest entry `R5c`, the driver runs the completion check, adds the round's section to the run summary and commits it with the round's last entry `R5` ticked, or ticks `R5` alone with the cause logged when the section could not be written or committed. A failed completion check parks the round. The driver then runs the configured end-of-run checks, and no engine session starts. An engine session takes over only at the round's QA entry `R4` or its docs entry `R5d` while that is open, or at `RG` when the gate launcher answered `in-session`; it then finishes the round, which gets no end-of-run checks.

**Where this task stops.** The schema's description and `docs/config.md` are Task 18's and say the same in the same order. The self-adopted copies under `harness-runs/` and `scripts/` are re-rendered after the merge and are not edited.

### Targets

- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/src/config/model.ts`
- `cli/templates/scripts/run-summary.sh`

**Work:**

- [ ] **The two graph lists.** In `cli/README.md` and `cli/templates/scripts/README.md`, after the `user_review_clarification_digest.graph.json` item, add `user_review_run_complete.graph.json`, *"which checks that round complete and commits its section of the run summary"*, in each list's own spelling (`flows/` prefix or none), moving the closing *"and"*. *"nine graphs only the run driver walks"* becomes *"ten graphs …"*, and *"all nine read by the run driver only"* becomes *"all ten read by the run driver only"*. In the scripts README, where the text on `run-summary.sh` names who calls `write-round`, add the run driver.
- [ ] **`flow_progress/README.md`.** The sentence listing the entries the driver flips on a round gains the last entry, `R5`, *"when it finished the round"*. The sentence saying where the engine session continues says: at the docs entry, `R5d`, while it is open, and at `RG` in the case already named there; otherwise the driver finishes the round and no session starts. *"at its last entry, `R5`, after the driver's statistics, observations and clarification digest"* goes.
- [ ] **`cli/src/config/model.ts`** → the doc comment of `ExecutionConfig.scriptDrivenPlanning`. After the clause on the clarification digest, add *"and then its completion step (the completion check, and the round's section of the run summary committed with the round's `R5` tick, or `R5` ticked alone with the cause logged when the section could not be written or committed) and the configured `endOfRunChecks`"*. *"at the round's docs entry when that is open and at its last entry, `R5`, otherwise"* becomes *"at the round's docs entry when that is open, finishing the round without the `endOfRunChecks`"*.
- [ ] **`run-summary.sh`'s header.** `write-round` is called by the run driver's completion step for a round, from the main checkout, or by the round's engine session. `put-back` stays the engine session's. No line of code changes.

**Verification:**

- `git diff` on `cli/src/config/model.ts` and on `cli/templates/scripts/run-summary.sh` changes comments alone.
- `git grep -n "at its last entry" -- cli` prints nothing.
- `git grep -l "user_review_run_complete" -- cli/README.md cli/templates/scripts/README.md` prints both files.

**Deviations from plan:**

- `flow_progress/README.md` named two `RG` cases, not one. Only the gate launcher's is kept: the driver makes the round's open test fixes itself (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py`, *"which it does only on an `in-session` gate round"*).
- `flow_progress/README.md` also names the QA entry, `R4`, as a place the engine session continues, as **The facts to state.** does; without it *"otherwise … no session starts"* would be false while `R4` is open.
- `cli/src/config/model.ts` → `scriptDrivenPlanningEnabled`'s doc comment said the round's closing steps stay the engine session's. It is corrected too, though the plan does not list it.
