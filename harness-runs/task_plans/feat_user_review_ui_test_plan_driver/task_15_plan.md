### Task 15 — Update the text an adopter receives about a driven round

**Goal:** Make the shipped READMEs and the setting's doc comments say that the driver updates a round's UI-test plan, and where the engine session takes over.

**Depends on:** Task 1 (the graph `user_review_ui_test_plan.graph.json`) and Task 9 (the driver resolves `RU`).

The facts to state: with `execution.scriptDrivenPlanning` on, the driver has the UI-test plan updated for the round's fixes after the last of them, and commits it. The engine session continues at the round's next open step, which is Run gates, since a headless round skips the QA run. With `phases.qa` off there is no update.

### Targets

- `cli/README.md`
- `cli/src/config/model.ts`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/ui_test_plans/README.md`

**Work:**

- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: name the new graph beside `user_review_fixes.graph.json`, read by the run driver only, and correct the count of such graphs in each sentence.
- [ ] `model.ts`: the doc comment of `scriptDrivenPlanning` and that of its reader `scriptDrivenPlanningEnabled` add the update, and say what stays the engine session's.
- [ ] `flow_progress/README.md`: on a driven round the engine session continues after the UI-test plan update, at Run gates.
- [ ] `ui_test_plans/README.md`: on a driven round the run driver commits the update, under the same subject, together with the round's ledger tick. An update that was interrupted is done again from the committed plan, so commit an edit of your own before you answer or resume.

**Verification:**

- `grep -rnE "from the UI-test plan update on|the UI-test plan update, or Run gates" cli/README.md cli/src cli/templates --include=*.md --include=*.ts` finds nothing.
- `model.ts` changes in comments only.
