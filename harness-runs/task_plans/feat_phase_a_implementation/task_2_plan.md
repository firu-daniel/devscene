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
- [ ] `cli/test/watcher-planning-driver.test.mjs`. Under the new rule `PLANNED_LEDGER` (`P0`–`P3` `[x]`, `A` and every later id `[ ]`) has Phase A pending, so it no longer isolates the answered-park clause. (1) Add a constant `PHASE_A_DONE_LEDGER` beside `PLANNED_LEDGER`, built the same way with `P0`–`P3` **and** `A` `[x]` and `A1.5g` onward `[ ]`, under a one-line doc comment saying so; `PLANNED_LEDGER` itself and its other reader (the `next: done` hand-off case, which ticks every line) stay unchanged. (2) In the existing `for (const [name, withPair] of [...])` loop, plant `PHASE_A_DONE_LEDGER` in place of `PLANNED_LEDGER` in both arms, so neither planning nor `A` is pending and only the answered-park clause can launch the driver: the `true` arm keeps asserting `['uv', 'engine']` and no off line, now proving `planning_driver_answered_park` alone launches it; the `false` arm keeps asserting `['engine']` and one off line, which now ends with the literal `the ledger's planning and Phase A are both done, so neither is pending`. Keep both test titles exactly as they are — `docs/watcher.md` → **When a launch takes it.** cites the `true` arm's title, *"planning done on the ledger and an answered pair the driver raised at a function node waits: the driver is launched"*, and that citation stays valid only while the title is unchanged; the titles stay true, since planning is done on that ledger. (3) Add one new case planting `PLANNED_LEDGER` with no answered pair: the driver is launched (`['uv', 'engine']`, no off line). No other existing case in the suite plants a ledger with planning done and `A` `[ ]` while expecting the driver off — `grep -n "planning is not pending" cli/test/watcher-planning-driver.test.mjs` finds only the loop's `false` arm; re-run that grep and treat any hit outside the loop as owed the same change. Read how the suite plants a ledger and stubs the driver before editing, and assert on the literal reason text.
- [ ] `cli/src/config/model.ts`: the `scriptDrivenPlanning` doc comment reads that a run the watcher launches drives the task engine's planning **and Phase A** by script rather than by the orchestrator; keep the rest of the sentence and its `hr_script_driven_planning` / `scriptDrivenPlanningEnabled` references.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the new `PLANNED_LEDGER` launch case and both arms of the reworked `withPair` loop included.
- `grep -n "planning is not pending" cli/test/watcher-planning-driver.test.mjs` prints nothing.
- `grep -n "so planning is not pending" cli/templates/scripts/autonomous-watcher.sh` prints nothing.
