### Task 4 — State the driver's part of the docs entry in the ledger rules and the flow document

**Goal:** Bring the plugin's statements about the docs entry `Dd` in line with a run driver that surveys the branch, commits the target list and ticks `Dd` itself when there is nothing to write.

**The behaviour to state.** With script-driven planning and the docs phase on, the driver runs the docs survey after the Run gates. It ends in one of three ways:

- The survey found targets: the list is committed, `Dd` stays `[ ]`, and the engine session starts at `Dd` and at the list's first open target.
- There is nothing to write: the list is committed with its reason and `Dd` ticked in the same commit, and the driver goes on.
- The survey failed, or the list's commit was refused: the cause is logged, `Dd` is ticked alone, and the driver goes on.

An engine session still ticks `Dd` in a commit of its own.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` → the sentence "The run driver flips `Ds`, `Do` and `Dc` when it ran those steps.": add `Dd`, limited to a survey that left nothing to write or failed.
- [ ] The same file → `### 1.6`, "and so does `Dd` always, because the docs phase's commits are its own": limit it to a `Dd` the engine session flips.
- [ ] `plan_orchestration_instructions_autonomous.md` → **Phase D's five entries**, the `Dd` bullet: replace "its auto-skip included" with wording that names the end where nothing needed a survey. Add no account of the driver there: a session that finds the driver's section already resumes from it through `docs_phase_instructions.md` → `### Entering the phase`.
- [ ] `AUTONOMOUS_FLOW.md`, the **Routing of the planning loop** row: replace "then, once the docs entry `Dd` is resolved, walks `flows/task_branch_statistics.graph.json`" with the walk of `flows/task_docs_survey.graph.json` (one headless `docs-writer` session, or none when only listed paths changed; the list committed; the hand-off at `Dd` when it has targets), then the statistics walk.
- [ ] `AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).**: say that on the script-driven path the driver makes the survey and commits the list, and the engine session writes the documents from it.

**Verification:**

- `grep -rn "auto-skip" plugin` prints nothing.
- `grep -n "task_docs_survey" plugin/docs/AUTONOMOUS_FLOW.md` finds the routing row.
- No edited instruction sentence describes the driver unless the agent reading it acts differently because of it.
