### Task 4 — State who ticks the docs entry when the driver writes the documents

**Goal:** Bring the plugin's statements about the docs entry `Dd` in line with a run driver that runs the whole docs phase of a task run.

**The behaviour to state.** With script-driven planning and the docs phase on, the driver surveys the branch, writes and reviews each document, commits each with its tick in the target list, updates the index where one exists, ticks `Dd` and goes on. No failure in the phase stops the run. The driver leaves `Dd` open, and the engine session runs the phase, in two cases: the list holds another run's section that this run's section does not come before, and the docs phase was found off. In a user-review fix run, and with the driver off, the engine session runs the phase as it does today.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` → `### 1.5 Who flips`: the sentence "The run driver flips `Ds`, `Do` and `Dc` when it ran those steps, and `Dd` only when its docs survey left nothing to write or failed." becomes one saying that the driver flips `Dd`, `Ds`, `Do` and `Dc` when it ran those steps. Leave `### 1.6` as it is: its rule covers the `Dd` the orchestrator flips.
- [ ] `AUTONOMOUS_FLOW.md`, the **Routing of the planning loop** row: replace the part on `flows/task_docs_survey.graph.json` with the whole walk: the survey and its committed list, one `docs-writer` session per document, a `docs-reviewer` session per review with at most three revisions, one commit per document with its tick, the index, then `Dd` ticked. Name the two cases that hand off at `Dd`.
- [ ] `AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).**: replace the sentence saying the driver commits the list and the engine session writes the documents from it.

**Verification:**

- `grep -rn "engine session writes the documents" plugin` prints nothing.
- No edited instruction sentence describes the driver unless the agent reading it acts differently because of it.
