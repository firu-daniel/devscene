### Task 2 — Say in the CLI's descriptions that the driver writes a round's closing observations

**Goal:** Make every description the `cli` layer ships say that, with `execution.scriptDrivenPlanning` on, the run driver writes a headless user-review round's closing improvement observations after its branch statistics, and that the engine session then takes over at the round's clarification digest.

**Depends on:** Task 1, which ships `user_review_improvement_observations.graph.json`.

**What the driver does, stated once for every description below.** After the round's branch statistics, with `R5s` resolved, the driver walks `user_review_improvement_observations.graph.json`. A script, never an agent, derives the round's counted conditions and writes them in the branch's observations file under the round's label, `# User-review fix round <n>`, which follows the driver's own `# Run driver — <UTC time>` sections. Any text after the number is ` — ` and the titles of the round's fix-plan entries, read from the committed fix plan. The file is committed with the round's `R5o` tick; a failed write or commit is logged and `R5o` is still ticked. The engine session then starts at `R5c`, the clarification digest. An engine session that still runs the round's observations step, because `R5d` was open or the setting is off, writes its block beneath its own round label, as today.

**Where this task stops.** The schema's description and `docs/config.md`'s row are Task 17's, and carry the same sentence as `ExecutionConfig.scriptDrivenPlanning` here. The self-adopted copies under `harness-runs/` are re-rendered after the merge and are never edited here.

### Targets

- `cli/src/config/model.ts`
- `cli/README.md`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/flow_progress/README.md`

**Work:**

- [ ] **`cli/src/config/model.ts` → `ExecutionConfig.scriptDrivenPlanning`'s doc comment.** After its round's branch statistics clause, add: *"and then its closing improvement observations (the round's counted conditions written under the round's label and committed with the round's `R5o` tick, or `R5o` ticked alone with the cause logged)"*. Where the comment says where the engine session takes over after the statistics, it now names the round's clarification digest instead of its improvement observations.
- [ ] **`cli/README.md` and `cli/templates/scripts/README.md`.** In the sentence that lists a round's graphs, add `user_review_improvement_observations.graph.json`, which writes that round's closing improvement observations and commits them, directly after `user_review_branch_statistics.graph.json`. In `cli/templates/scripts/README.md`, the count *"all seven read by the run driver only"* becomes *"all eight"*.
- [ ] **`cli/templates/state-dir/improvement_observations/README.md`.** In the first paragraph, the sentence *"On a hands-on-review round the driver starts, it writes its sections under the same heading with no closing label after them, and the engine session writes its block beneath the round's own label."* becomes: on a round the driver starts, it writes its sections under the same heading; once it has run the round's closing step, the round's closing observations follow them under the round's label, `# User-review fix round <n>`, which the driver writes, and only an engine session that still runs that step writes its block beneath a round label of its own. In the second paragraph, *"on a delivery run it runs the closing step itself when it reaches it"* also names a hands-on-review round.
- [ ] **`cli/templates/state-dir/flow_progress/README.md`.** In the paragraph opening *"The writer is always the run's **driving fork**"*, after the driver flipping `R5s`, add that it flips the round's observations entry, `R5o`, when it writes the round's closing observations. In the paragraph opening *"The file is created once per branch"*, the engine session continues after the driver's statistics and observations at the round's clarification-digest entry, `R5c`, in place of `R5o`.

**Verification:**

- `git grep -n "user_review_improvement_observations" -- cli/README.md cli/templates/scripts/README.md` prints one line per file.
- `git grep -n -e "improvement-observations entry, .R5o., after the driver's statistics" -e "no closing label after them" -- cli/templates/state-dir` prints nothing.
- `git diff -- cli/src/config/model.ts` touches the doc comment only: no code line changes.

**Deviations from plan:** The plan changed the graph count only in `cli/templates/scripts/README.md`. `cli/README.md` states the same count (*"seven graphs only the run driver walks"*), which would have been wrong once the eighth graph was listed, so it now reads *"eight graphs"* as well.
