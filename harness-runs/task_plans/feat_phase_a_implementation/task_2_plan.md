### Task 2 — Launch the run driver when Phase A is pending, not only planning

**Goal:** A watcher launch or resume takes the run driver when the run's ledger has planning **or Phase A** pending, so a run paused, budget-stopped or parked inside Phase A resumes on the driver rather than in an engine session.

**Why.** Today `planning_driver_ready` takes the driver only when the ledger is absent, its first phase (`P0`–`P3`) is pending, or a driver-raised park is answered. Once the driver owns row `A` (Tasks 10 and 12), a drive that stops inside Phase A on a PAUSE or the time check leaves `P1`–`P3` `[x]` and `A` `[ ]`; the next launch would then skip the driver and the engine session would run the rest of Phase A itself. A driver park raised inside Phase A is already covered by the answered-park clause (`planning_driver_answered_park`), which this task keeps.

**Where this task stops.** It changes which launches take the driver, and the configuration key's TypeScript doc comment. The driver's rows are Tasks 10 and 12; the schema description and `docs/config.md` row are Task 14's; `docs/watcher.md` is Task 15's. Do not edit the self-adopted copies under `scripts/` — they are `init`'s output in this checkout and are re-rendered after the merge.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_ready`, and the header paragraph `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.`'s READY bullet
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/src/config/model.ts` → the doc comment on `scriptDrivenPlanning`

**Work:**

- [ ] `planning_driver_ready`: `hr_ledger_phases` prints `<engine> <round> <s1> <s2> <s3> <s4>`, where `<s1>` is planning (`P0`–`P3`) and `<s2>` is `A` on the task engine (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_ledger_phases`, `p2="A"`). Take the driver when `<s1>` **or** `<s2>` is `pending`, or the answered-park clause holds; otherwise set `PLANNING_DRIVER_OFF_REASON` to `the ledger's planning and Phase A are both done, so neither is pending` — this replaces `the ledger's first phase is '…', so planning is not pending`. Every other check and its order is unchanged.
- [ ] The header's READY bullet: replace *"either the run's ledger is absent or its first phase is pending"* with *"either the run's ledger is absent or its planning phase or Phase A is pending"*; nothing else in the paragraph changes.
- [ ] `cli/test/watcher-planning-driver.test.mjs`: add a case whose ledger has `P0`–`P3` `[x]` and `A` `[ ]` and no answered pair — the driver is launched; and a case with `P0`–`P3` and `A` `[x]`, `A1.5g` `[ ]`, no answered pair — the driver is not launched and the `watcher.log` line carries the new reason. Keep the existing case *"planning done on the ledger and an answered pair the driver raised at a function node waits: the driver is launched"* passing unchanged. Read how the suite plants a ledger and stubs the driver before writing the cases, and assert on the literal reason text.
- [ ] `cli/src/config/model.ts`: the `scriptDrivenPlanning` doc comment reads that a run the watcher launches drives the task engine's planning **and Phase A** by script rather than by the orchestrator; keep the rest of the sentence and its `hr_script_driven_planning` / `scriptDrivenPlanningEnabled` references.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the two new cases included.
- `grep -n "so planning is not pending" cli/templates/scripts/autonomous-watcher.sh` prints nothing.
