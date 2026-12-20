### Task 21 — Update the text an adopter receives about a driven round

**Goal:** Make the shipped READMEs and the setting's doc comments say that the driver implements a round's fixes.

**Depends on:** Task 4 (the graph `user_review_fixes.graph.json`), Task 14 (the driver ticks `R3`) and Task 18 (a GitHub job carries the unfinished fix's review files).

The facts to state: with `execution.scriptDrivenPlanning` on, the driver implements each open fix of the round's plan, has every layer reviewed, and commits each fix with its review files. The engine session continues at the round's next open step, which is the UI-test plan update, or Run gates where `phases.qa` is off.

### Targets

- `cli/README.md`
- `cli/src/config/model.ts`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md`

**Work:**

- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: name the new graph beside `user_review_fix_planning.graph.json`, read by the run driver only.
- [ ] `model.ts`: the doc comment of `scriptDrivenPlanning` and that of its reader `scriptDrivenPlanningEnabled` add the fixes, and say what stays the engine session's.
- [ ] `flow_progress/README.md`: on a driven round the driver also flips `R3`, and the engine session continues after the fixes.
- [ ] `user_review_fix_plan_point_reviews/README.md`: the run driver reads the folder too. It counts a layer's failed reviews from the files that are not committed yet, so deleting one gives the fix extra reviews. A later round of the same `<K>` adds files to the same folder.

**Verification:**

- `grep -rnE "implementing the (fixes|findings)" cli/README.md cli/src cli/templates` shows no text that still gives the fixes of a driven round to the engine session.
- The whole-tree type check passes, since `model.ts` changes in comments only.
