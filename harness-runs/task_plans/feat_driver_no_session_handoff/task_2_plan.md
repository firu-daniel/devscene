### Task 2 — Update the shipped artifact READMEs for a driver that finishes its own runs

**Goal:** The READMEs an adopter receives state that an engine session does a run's work only where the driver could not start, and say what the driver does in the cases that used to be handed over.

**Behaviour to describe** (built by later tasks; describe it as it will ship):

- With the sandbox turned off by the repository (`sandbox.optOut`), the driver runs the gates itself, unsandboxed.
- A docs phase found off while the ledger's docs entry (`Dd` on a task run, `R5d` on a round) is open parks the run with a question. Answered with `phases.docs` set back to `true` and committed, the run writes the documents. Answered with it left `false`, the run records the phase as off, marks the entry `[-]` and goes on.
- A committed target list that cannot be read closes the docs entry; the list keeps its content, and the cause is in the run log and the run's observations.
- A headless run skips the interactive tests even when its ledger has their entry (`E`, or `R4` on a round) open: it marks the entry `[-]` and adds `qa` to the ledger's `- remote-skipped:` line.
- An engine session still runs a whole launch whose driver is not ready. Keep every statement of that.

### Targets

- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/clarification_digests/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/test_fix_plans/README.md`

**Work:**

- [ ] `cli/templates/scripts/README.md`: in *"An engine session runs only where the driver could not start, … or handed the run over"*, drop the hand-over half.
- [ ] `clarification_digests/README.md`: in *"where the driver could not start or handed the run over with the step still open"*, drop the hand-over half.
- [ ] `docs_catalog/README.md`: in the sentence opening *"An engine session does this work instead when the driver could not start, when the driver could not read the committed list, and when the driver found `phases.docs` off"*, keep the first case only, and state the park and the closed entry from the list above.
- [ ] `flow_progress/README.md`: replace the sentence opening *"After a driver that did start, an engine session continues from the ledger at the round's QA entry, `R4`"* with: a driver that started finishes the round. State the skipped interactive-test entry, and that the driver re-marks the docs entry only on an answered park.
- [ ] `test_fix_plans/README.md`: in the last sentence, drop *"and implements the fixes where the gate launcher could not run the gates sandboxed"*; the driver implements them there too.

**Verification:**

- `git grep -nE 'handed the run over|handed over|could not run the gates sandboxed' -- cli/templates` prints nothing.
- Every remaining `engine session` sentence in the five files names a driver that could not start, a run without the driver, or a writer both routes share.

**Deviations from plan:**

- `flow_progress/README.md` also defined `[-]` as *"a phase excluded before the run began"*. An answered docs park marks an entry `[-]` during the run, so it now reads *"a phase the run leaves out"*.
- Two remaining `engine session` sentences fall outside the three kinds the last verification bullet lists: `docs_catalog/README.md` (*"ends the run there, with no engine session"*) and `flow_progress/README.md` (*"no engine session continues it"*). Both say that no session starts, so neither describes a hand-over.
