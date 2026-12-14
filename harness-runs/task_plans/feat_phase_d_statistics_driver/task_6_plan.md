### Task 6 — State each engine's ledger entry in the docs, observations and digest modules

**Goal:** Correct the three shared step modules, which today say their step has no ledger entry in either engine. That stays true for the user-review engine and stops being true for the task engine.

**Depends on:** Task 3, which defines the task engine's entries `Dd` (docs), `Do` (observations) and `Dc` (digest) and their two flip forms. The tick rides the step's commit with `--flip <id>`, or is made alone with `--artifact ledger-flip --entry <id> --push`.

**Where this task stops.** Both engines activate these modules, so each module says what the step does and lets the activating override name the entry. Task 5 has the task fork's overrides name them. The user-review fork's overrides still name `R5`, as the entry the write must precede, and are not edited.

### Targets

- `plugin/instructions/docs_phase_instructions.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/clarification_digest_instructions.md`

**Work:**

- [ ] **The seam item** in the observations and digest modules (*"What the activating flow's Override I supplies"*, *"What the activating flow's Override J supplies"*, item 1). The override names either the entry this step owns, as in the task engine, or the terminal entry its write must precede, as in the user-review engine.
- [ ] **`## Ledger / resume`** in those two modules.
  - Where the step owns an entry, the entry is resolved when the step landed its commit, had nothing to write, or failed and logged why. A resume that finds it resolved skips the step and never retries it.
  - Where it owns none, today's text stands: the step re-runs inside Phase D and must land before the terminal flip.

  The observations module's **Ordering constraint** is limited to the second case; keep its `R5` reference and drop `D`.
- [ ] **`## Commit mechanics`** in those two modules.
  - Where the step owns an entry, the same call also carries `--flip <entry>`.
  - A step that changed no file flips alone instead of calling the wrapper on the unchanged file. A file changed only by the machine-path rewrite counts as changed.
  - After a refused call, do the stated revert first, then flip alone.

  The fenced commands and the exit-code duties stay as they are for the engine whose step owns no entry.
- [ ] **The observations module's bullet text.** In `## Surfacing it in the Done summary`, remove the comparison with the statistics bullet, which no longer omits itself when nothing was written.
- [ ] **The docs module.** Add to `## Where it runs & the non-blocking rule`: where the activating override names an entry for this phase, that entry is flipped alone when the phase ends, on every ending — docs committed, auto-skipped, or failed and logged.

**Verification:**

- `grep -n -e "flip of its own" -e "flow-progress-ledger entry" plugin/instructions/improvement_observations_instructions.md plugin/instructions/clarification_digest_instructions.md` shows only lines limited to an engine whose step owns no entry.
- Read each module with the user-review fork's overrides: its behaviour is the same as before, with one `R5` and no new flip.
- The rule for what resolves an entry is cited from `autonomous_pause_and_ledger.md` §1.2, not defined a second time.

**Deviations from plan:**

- The plan names three sections per module. Other lines in the observations and digest modules also said an unchanged file always reaches the wrapper and exits 3, or that a skipped step issues no call. Those are now limited to a step that owns no entry: in the observations module, `## Where it runs & the non-blocking rule`, `## Where it is written` and `## Push`; in the digest module, `## Where it is written` and `## Surfacing it in the Done summary`.
- The re-stage call after a refusal carries no `--flip`. The plan did not say so; with the flag, `commit-on-branch.sh` would tick and commit the ledger instead of returning exit 3.
- **Assumption:** a file an interrupted session left uncommitted counts as changed, so it rides on the step's commit instead of being stranded by a lone flip. Reversible: one sentence in each module.
