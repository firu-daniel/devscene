### Task 8 — Launch the run driver while the statistics entry is open

**Goal:** Make the watcher take the driver on a launch whose only work left for it is the branch statistics. Without this, a run resumed after the docs phase would go straight to the engine session.

**Depends on:** Task 7, which declares `STATISTICS_ENTRY: Final = "Ds"` in `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. This task's mirror test reads that line.

**The ids this task writes in fixtures.** The task ledger's Phase D entries, in order: `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest, `D`. The driver owns `Ds` alone.

**Where this task stops.** The watcher does not test whether `Dd` is open: the driver itself hands off at the first open entry it does not own. `docs/watcher.md` quotes the reason string and is Task 16's. The copy under `scripts/` is re-rendered after the merge.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/src/config/model.ts`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] **The mirror.** `PLANNING_DRIVER_REVIEW_ENTRIES` becomes `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds`. Its comment names `STATISTICS_ENTRY` after `RUN_GATES_ENTRY`, and the branch-statistics row among the rows it mirrors. The header's READY paragraph gains the same entry and row.
- [ ] **The off reason.** `PLANNING_DRIVER_OFF_REASON` in `planning_driver_ready` becomes `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase and the branch statistics are all done, so none is pending`.
- [ ] **The model comment.** `ExecutionConfig.scriptDrivenPlanning`'s doc comment in `cli/src/config/model.ts` adds the branch statistics to what the key drives by script.
- [ ] **The suite's fixtures.** `OFF_REASON`, the mirror test's expected list and its name, the stub driver's `later` ids, `PLANNED_LEDGER` and `phaseADoneLedger` carry the new entry. `phaseADoneLedger` takes marks for `Dd`, `Ds`, `Do` and `Dc`, open by default, and `REVIEWS_DONE_LEDGER` has `Ds` resolved.
- [ ] **The cases.**
  - `G` done, `Dd` `[-]` and `Ds` open: the driver is launched, then the engine session.
  - `G` and `Dd` done and `Ds` open: the same, which is the launch after a docs phase.
  - `Ds` done with `Do`, `Dc` and `D` open, and no answered park waiting: the driver is off, with the new reason. This replaces the *"G done and only D open"* case.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes, its mirror test and its off-reason literal test among the cases.
- `git grep -n "the skeptic review and the Run gates phase are all done" -- cli` prints nothing.
