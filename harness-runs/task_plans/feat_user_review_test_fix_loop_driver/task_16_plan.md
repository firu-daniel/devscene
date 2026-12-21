### Task 16 — Update the text an adopter receives about a round's test fixes

**Goal:** Make the text an adopter receives say that, with `execution.scriptDrivenPlanning` on, the run driver also makes and reviews a round's test fixes and runs the gate rounds after them. That text is the setting's doc comments, the CLI's and the shipped scripts' READMEs, and the test fix plans folder's README. It must also say that the engine session takes over after the round's Run gates, and at `RG` only when the gate launcher cannot run the gates sandboxed.

**Depends on:** Task 9, which makes the driver do what this text states.

**Where this layer stops.** Comments and prose only; no behaviour changes, and no test asserts these sentences. The schema's description and `docs/config.md` are Task 17's, and they carry the same wording as the `scriptDriven` doc comment below.

### Targets

- `cli/src/config/model.ts` (doc comments only)
- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/test_fix_plans/README.md`

**Work:**

- [ ] `model.ts`, the doc comment on the `scriptDrivenPlanning` field. Replace "its Run gates up to its test fixes (… a plan with nothing fixable and a fail at the round cap parking the round); the engine session takes over at the round's closing steps after a pass, and at `RG` to make and review the open test fixes and run the round's further gate rounds, and runs the round's whole Run gates when the gate launcher cannot run them sandboxed" with: "its Run gates and its test fixes (each gate round's launch and wait, `RG` ticked on a pass, and on a fail the round's test fix plan written, checked by the architecture gate and committed, then each of its fixes implemented, reviewed layer by layer and committed with its review files before the next gate round, a plan with nothing fixable, a fix that cannot be made, a layer's fifth failed review and a fail at the round cap parking the round); the engine session takes over at the round's closing steps, and runs the round's whole Run gates when the gate launcher cannot run them sandboxed".
- [ ] `model.ts`, `scriptDrivenPlanningEnabled`'s doc comment: "and its Run gates up to its test fix plan, by script? The round's test fixes, the gate rounds after them and its closing steps stay the engine session's" becomes "and its Run gates with their test fixes, by script? The round's closing steps stay the engine session's".
- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: the clause on `user_review_run_gates.graph.json` ends "…, on a fail, has the round's test fix plan written, checked by the architecture gate and committed, and then has each of its fixes implemented, reviewed and committed".
- [ ] `cli/templates/state-dir/test_fix_plans/README.md`, the sentence on a user-review round the run driver started: the driver writes the round's index, has the architecture reviewer check it and commits it, then implements, reviews and commits its fixes through row `G.4`. An engine session implements them only when the gate launcher could not run the gates sandboxed.

**Verification:**

- `git grep -nE "up to its test fix|the gate rounds after them|make and review the open test fixes|an engine session implements its fixes" -- cli/src/config/model.ts cli/README.md cli/templates/scripts/README.md cli/templates/state-dir/test_fix_plans/README.md` finds nothing. Each alternative matches only the old text: `the gate rounds after them` sits on one line of today's `scriptDrivenPlanningEnabled` comment, and none of the four replacements above carries it. The new sentence "The round's closing steps stay the engine session's" is expected to stay and is not searched for.
