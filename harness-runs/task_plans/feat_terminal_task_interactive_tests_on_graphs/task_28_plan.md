### Task 28 — Take the tests out of the shared autonomous modules

**Goal:** The ledger module and the observations module, which a typed task run and a typed user-review round share, state each one's part rightly: a task run's session flips no entry and notes only what it met in the fixes, while a round's session still runs its tests and flips `R4`.

**Depends on:** Task 27: the orchestration fork's session makes the fixes of a failed round, adds its notes after the last one and returns. It flips nothing.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/dispatch_discipline_instructions.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` → `### 1.5 Who flips`: every entry of a task run is the flow host's, `E` included. The fixes fork keeps `R4`. `### 1.7`: a task run's session resumes at the fixes the flow host hands it, never from the ledger by itself; the user-review paragraph stays.
- [ ] The templates of `### 1.3` stay byte for byte: the flow host and its tests read them. So do `### 1.6` and section 2, which the round's session and the fixes still use. Where an example there names an entry a task run's session no longer flips, change the example only if it is now wrong.
- [ ] `improvement_observations_instructions.md`: its scope names both readers, the session that makes a task run's fixes and the session that runs a round's tests. The conditions are checked at the point the citing fork's Override names, which is no longer always "before you flip the interactive tests' ledger entry".
- [ ] `dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`: the write point of a task run's fixes is after the last fix of each failed round, before the session issues the flow host's command. Each round's block is added to the same record. Every other flow's write point stays.

**Verification:**

- `grep -rn "flip" plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/improvement_observations_instructions.md` shows no sentence that has a task run's session flip `E`.
- `user_review_fixes_instructions_autonomous.md` cites both modules and still finds every rule it names.
