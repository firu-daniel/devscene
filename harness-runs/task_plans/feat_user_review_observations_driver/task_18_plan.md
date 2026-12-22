### Task 18 — Say in the watcher, remote-execution and instruction-file documents that the driver writes a round's observations

**Goal:** Make the three developer documents say that the run driver writes a headless round's closing observations after its statistics, under the round's label, and that the engine session takes over at `R5c`.

**Depends on:**

- Task 1: `flows/user_review_improvement_observations.graph.json` — `write` adds the round's closing observations under the round's label; `commit` commits the file with `R5o` ticked, as `chore: Log improvement observations for <branch>`; `tick` ticks `R5o` alone, as `chore: Flow progress R5o for <branch>`, when that commit did not land; terminal `observations_end`. It dispatches no agent.
- Task 4: `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override I skips itself when `R5o` is resolved, and its **D.2 Done summary.** counts the `## ` lines `HEAD`'s observations file holds beyond the round's ledger commit's.
- Task 13: the row is last in `PHASE_TABLES["user_review"]`, its sixth, owning `R5o`, narrated under `[roundobs-drive] `; its walk lives under `<state_dir>/.flow_walker_state/user_review_improvement_observations/`.
- Task 9: the label is `# User-review fix round <n>`, then ` — ` and the fix plan's titles where it has any; the counted conditions are a unit with three or more review rounds, a phase or reviewer that changed nothing, a commit that changed only an index and a unit closed without a fix, over this round's units only.

**Where this task stops.** The decision record is Task 19's. This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] **`docs/watcher.md` → the flows table.** A row for `flows/user_review_improvement_observations.graph.json`, directly after the `flows/user_review_branch_statistics.graph.json` row, in that row's form: what each node does with its subjects, and *"read only by the run driver, `devscene-run-driver --engine user_review`, which hashes it and walks it as that engine's sixth phase row, owning `R5o`"*, never executed, write-protected as the planning graph is, agent-invocable `no`.
- [ ] **`docs/watcher.md` → **The sequence for a user-review round.**.** Step 6's last sentence becomes *"It goes on to the round's observations, or hands off at `R5d` while that is open."* A new step 7: **The driver writes the round's closing observations.** It walks the graph, narrated under `[roundobs-drive] `, with no agent session; a script counts the conditions over this round's units, writes them under the round's label after the driver's own sections, and commits the file with `R5o` ticked; a failed write or commit is logged and `R5o` is ticked alone; it hands off at `R5c`. The old step 7, now 8, says the engine session continues at `R5c` after the driver's statistics and observations, in place of `R5o`; the old step 8 becomes 9.
- [ ] **`docs/remote-execution.md` → **The walker state.**.** The list of a round's walks gains the observations walk, under `user_review_improvement_observations/`, after `user_review_branch_statistics/`.
- [ ] **`docs/instruction-files.md`.** The bullet **With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 alone.** becomes *"… runs the round's D.1 and its observations step."*, its second sentence unchanged, then: it writes the round's closing observations itself and ticks `R5o`, and the engine session runs the round's closing steps from `R5c`; Override I skips itself when `R5o` is resolved, and its **D.2 Done summary.** rule reads the driver's entries off `HEAD`; a change to the four counted conditions, the round's label or that rule is therefore also an edit to `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py` or `host/observations.py`.

**Verification:**

- `git grep -n "user_review_improvement_observations" -- docs/watcher.md docs/remote-execution.md` prints the flows-table row, the new step and the walker-state list.
- `git grep -n "R5o. after the driver's statistics" -- docs/watcher.md` prints nothing.
- The steps of **The sequence for a user-review round.** run 1 to 9 with no gap.

**Deviations from plan:**

- `docs/instruction-files.md`: the bullet's old third sentence, *"The engine session runs every other closing step from the ledger's first open entry."*, is replaced by the new *"… runs the round's closing steps from `R5c`"* clause. The kept `promptSource` sentence now names *"the statistics graph"* and drops its *"therefore"*, so that it cannot be read as pointing at the observations graph.
- **Assumption:** `docs/watcher.md` step 7 spells out the four counted conditions and the round's label (`# User-review fix round <n>`, then ` — ` and the fix plan's titles) as the Depends-on line for Task 9 states them. That way the step says what *"the conditions"* and *"the round's label"* are. This is reversible: removing that clause changes no other step.
