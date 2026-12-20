### Task 13 — Update the text an adopter receives about the driver and the plan update

**Goal:** Bring the `cli` layer's own text in line with a round the run driver starts and a headless round that updates the UI-test plan.

**Depends on:** Task 12, which makes the watcher launch the driver for user-review rounds.

**What changed, for the text.** With `execution.scriptDrivenPlanning` on, the run driver starts each headless user-review round: the review file check, the round's ledger, the prompt-injection screen, then the working tree check. An engine session does the rest from fix planning. Whatever the setting, a round's ledger has an entry of its own, `RU`, for the UI-test plan update. A headless round does that update and skips only the QA run.

### Targets

- `cli/src/config/model.ts` (the doc comment on `scriptDrivenPlanning`)
- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`, `improvement_observations/README.md` and `ui_test_plans/README.md` beside it

**Work:**

- [ ] `model.ts`: add to the comment that the setting also has the driver do a user-review round's start.
- [ ] The two script READMEs: name `flows/user_review_setup.graph.json` beside the setup graph, read only by the run driver.
- [ ] `flow_progress/README.md`: a hands-on-review round no longer has "five fix entries"; describe its entries without a count. Say that where the driver is on, it creates or replaces the round's ledger, and that a replacement keeps the earlier screening records.
- [ ] `improvement_observations/README.md`: the driver also writes its sections on a user-review round it starts, with no closing label after them. `ui_test_plans/README.md`: a headless round updates the plan too, and the QA run it skips is still owed from a terminal.

**Verification:**

- `git grep -n "five fix entries" -- cli` finds nothing.
- `npm run build --workspace cli` succeeds, and the tree guards these files select pass.
