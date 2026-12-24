### Task 3 — Describe the driver's own endings in the plugin's flow document

**Goal:** `plugin/docs/AUTONOMOUS_FLOW.md`, which people read, says the driver carries every run it starts to its end, and no longer says it hands a run to an engine session.

**Behaviour to describe** (built by later tasks; describe it as it will ship):

- When the gate launcher answers `in-session`, which only the main checkout's own permission profile with its sandbox off produces, the driver runs the round's gates itself, unsandboxed, and goes on. With the sandbox on, a launcher that refuses parks the run and no gate runs.
- A docs phase found off while `Dd` or `R5d` is open, by the driver or by the survey's agent, parks the run with a question; the answered run continues with the documents or without them.
- A committed target list that cannot be read closes `Dd` or `R5d` with the cause logged and observed.
- A headless run marks an open `E` or `R4` skipped and goes on.
- An open entry that no driver row runs ends the run as failed, and the log names the entry.
- The configured end-of-run checks are applied in every one of these runs before it finishes, except the failed one.
- An engine session still runs a launch whose driver could not start, without the end-of-run checks. Keep every statement of that.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The wiring-table row *Routing of the planning loop*: drop *"or handed the run over at an open entry"*, and replace the passage opening *"The driver leaves `Dd` open and hands the engine session off there in two cases only"* with the docs behaviour above.
- [ ] The row *Run gates phase*: replace *"and hands the engine session off at `G` only on `in-session`"* with the unsandboxed round.
- [ ] The row *Unattended hands-on-review entry point*: in the sentence opening *"An engine session starts where the driver could not start, and otherwise only where the driver leaves an entry open"*, keep the first case only.
- [ ] **6. The closing phase (Phase D).**: replace *"The driver leaves that entry to the engine session in two cases only"* and the two later *"handed the run over"* / *"handed the round over"* clauses.
- [ ] The passages on improvement observations and the clarification digest that say *"where no driver ran or the driver handed the run over with that step open"*: keep *"where no driver ran"*.

**Verification:**

- `git grep -nE 'hands the engine session off|handed the (run|round) over|leaves that entry to the engine session' -- plugin/docs/AUTONOMOUS_FLOW.md` prints nothing.
- Every heading the document had before the change is unchanged, since other files cite them.

**Deviations from plan:**

- Two passages the work list does not name were also changed, because the behaviour above makes them incomplete: **4. The interactive-test phase (Phase E, gated on `phases.qa`).** now says an open `E` or `R4` is marked skipped, and the sentence *"Three parks sit outside that policy"* now counts four, adding the docs phase found off.
- The closing clause of the row *Routing of the planning loop*, *"and hands the engine session off at the next open ledger entry"*, is replaced by the end-of-run checks and the failed run, which the first verification bullet requires.
