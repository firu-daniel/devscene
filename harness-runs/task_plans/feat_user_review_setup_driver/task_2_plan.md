### Task 2 — Give the UI-test plan update its own ledger entry, `RU`

**Goal:** Split the user-review ledger's `R4` in two in the ledger's contract: `RU` for the UI-test plan update, `R4` for the QA run alone.

**Background.** Today `R4` covers both, so a headless round, which seeds `R4` `[-]`, never updates the plan. The split holds whether or not `execution.scriptDrivenPlanning` is on.

**Where this task stops.** It changes the ledger contract only. How the fixes flow runs and flips the two entries is Task 3's. What §1.4 says about a round the run driver started is Task 4's, in this same file. Task 7 copies the template block below line for line.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] `### 1.3 Templates`, user-review engine block: insert, between `R3` and `R4`, `- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)`. Change the next line to `- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)`: the `no-op augment` outcome now belongs to `RU`.
- [ ] `### 1.3`, the marker and switch rules: add `RU` to the entries that may carry `[-]`. In the switch list, `phases.qa` reaches `P2` and `E`, and `RU` and `R4`. `remote-skipped: qa` reaches `E` and `R4` only, never `P2` or `RU`: a headless run or round still writes the plan a later QA run from a terminal executes.
- [ ] `### 1.4`, the user-review create and re-seed paragraph: `RU` and `R4` are each seeded `[-]` when `phases.qa` is `false`, and `R4` also when the `remote-skipped:` line names `qa`. Every other entry from `R1` on is `[ ]`.
- [ ] `### 1.5` and `### 1.7`: the fixes fork's row covers `R3`–`R5` with `RU` and `RG` included. Add to §1.7 step 4 that `RU` has no detail index: a resume that finds it `[ ]` dispatches the UI-test plan writer again.

**Verification:**

- `git grep -nw "R4" -- plugin/instructions/autonomous_pause_and_ledger.md` shows no line that still gives `R4` the plan update, and no list of `[-]` entries that names `R4` without `RU`.
- The task-engine template block is byte-identical to before.
- The tree guards this file selects pass (`devscene.config.json` → `treeGuards`).
