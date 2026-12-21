### Task 16 — Update the text an adopter receives about a driven round's Run gates

**Goal:** Make the shipped READMEs and the setting's doc comments say that the driver runs a round's gates and its test fix plan, and where the engine session takes over.

**Depends on:** Task 1 (the graph `user_review_run_gates.graph.json`) and Task 10 (the driver resolves `RG` on a pass and hands off at `RG` otherwise).

The facts to state: with `execution.scriptDrivenPlanning` on, the driver runs a headless round's gate rounds after its UI-test plan update, or after its fixes with `phases.qa` off. On a pass it ticks `RG`, and the engine session continues at the round's closing steps. On a fail it writes the round's test fix plan, has the architecture gate check it and commits it; when the plan has open fixes, the engine session makes and reviews them and goes on with the round's Run gates from there. A plan with nothing fixable and a fail at the round cap park the round. A launcher that cannot run the gates sandboxed hands the round's Run gates to the engine session.

**Where this task stops.** Prose only. Adopter-facing commands stay in fenced blocks, one per line. The developer documents are Task 18's.

### Targets

- `cli/README.md`
- `cli/src/config/model.ts`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/test_fix_plans/README.md`

**Work:**

- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: name the new graph beside `user_review_ui_test_plan.graph.json`, read by the run driver only, and correct the count of such graphs in each sentence that gives one.
- [ ] `model.ts`: the doc comment of `scriptDrivenPlanning` and that of its reader `scriptDrivenPlanningEnabled` add the round's Run gates up to its test fixes, and say what stays the engine session's.
- [ ] `flow_progress/README.md`: on a driven round the engine session continues after the driver's Run gates — at the closing steps after a pass, at `RG` when test fixes are open.
- [ ] `test_fix_plans/README.md`: on a driven round the run driver writes, checks and commits the round's index, and an engine session implements its fixes through row `G.4`.

**Verification:**

- `grep -rnE "UI-test plan update, (at|is) Run gates|continues at Run gates" cli/README.md cli/src cli/templates --include=*.md --include=*.ts` finds nothing that still says a driven round's engine session starts at Run gates.
- `model.ts` changes in comments only.

**Deviations from plan:**

- **Assumption:** `flow_progress/README.md`'s writer paragraph listed the driver's round entries as the screening entry, `R1`, `R2` and `R3` only; I added `RU`, and `RG` on a pass, so that list agrees with the new continuation sentence (`plugin/instructions/autonomous_pause_and_ledger.md` states both flips). This is prose only and reversible.
