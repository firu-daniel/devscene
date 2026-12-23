### Task 2 — Say in the state-directory READMEs and the config model that the driver runs a round's docs phase

**Goal:** Correct the three places in the `cli` layer that say the engine session runs a user-review round's docs phase whenever the run driver is on.

The behaviour to describe, which later tasks of this branch deliver: with `execution.scriptDrivenPlanning` on, once a headless round's Run gates have passed and with `phases.docs` on, the driver surveys what changed since the branch's last docs survey, adds the round's section to the target list, has each document written and reviewed, commits each with its tick, updates the documentation index where one exists, and ticks the round's docs entry, `R5d`. A failure is logged and `R5d` still ticked. The driver leaves `R5d` open, and an engine session finishes the round from there, in two cases only: the committed target list cannot be read, and the docs phase is found off while `R5d` is open.

### Targets

- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts` — the doc comment of `scriptDrivenPlanning`.

**Work:**

- [ ] `flow_progress/README.md`, the paragraph opening *"The writer is always the run's **driving fork**"*: add, before the statistics entry, that the driver flips the round's docs entry, `R5d`, when it ran the round's docs phase. Its list of the four best-effort closing steps stays.
- [ ] Same file, the paragraph that says where the engine session continues (*"at the round's QA entry, `R4`, or its docs entry, `R5d`, while that entry is open"*): the session continues at `R5d` only when the driver left it open, in the two cases above.
- [ ] `docs_catalog/README.md`: the driver does a delivery run's **and** a hands-on-review round's docs phase. The sentence *"The engine session does this work instead when the driver is off, in a hands-on-review round, and when the driver cannot read the committed list"* loses its middle case and gains the docs phase found off.
- [ ] `model.ts`: the comment of `scriptDrivenPlanning` names the round's docs phase between its Run gates and its branch statistics (the survey and its target list, each document's write, review and commit, and the documentation index, `R5d` ticked), and says that the engine session takes over at the round's docs entry only when the driver left it open. The rest of the comment stays.

**Verification:**

- `grep -n "in a hands-on-review round" cli/templates/state-dir/docs_catalog/README.md` finds no sentence that gives a round's docs phase to the engine session.
- Each of the three texts names both cases in which the engine session still takes over, and says nothing about a task run that it did not say before.
- The self-adopted copies under `harness-runs/` are unchanged: they are re-rendered after the merge.

**Deviations from plan:**

- The plan names only the doc comment of the `scriptDrivenPlanning` field. The doc comment of `scriptDrivenPlanningEnabled` in the same file said *"An open docs entry stays the engine session's"*, which this branch makes false, so it was corrected too: only an entry the driver left open is the engine session's.
