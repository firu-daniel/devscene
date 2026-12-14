### Task 14 — Launch the run driver while the observations entry is open

**Goal:** Make the watcher take the driver on a launch whose only work left for it is the closing observations. Without this, a run paused between the two steps would give the observations to the engine session.

**Depends on:** Task 13, which declares `OBSERVATIONS_ENTRY: Final = "Do"` in `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. This task's mirror test reads that line.

**The ids this task writes in fixtures.** The task ledger's Phase D entries, in order: `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest, `D`. The driver owns `Ds` and `Do`.

**Where this task stops.** The driver itself hands off at an open entry it does not own, so the watcher does not test `Dd`. `docs/watcher.md` quotes the reason string and is Task 23's. The copy under `scripts/` is re-rendered after the merge.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/src/config/model.ts`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] **The mirror.** `PLANNING_DRIVER_REVIEW_ENTRIES` becomes `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do`. Its comment and the header's paragraph on the ready test name `OBSERVATIONS_ENTRY` and the observations row.
- [ ] **The off reason.** It becomes `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics and the improvement observations are all done, so none is pending`.
- [ ] **The model comment.** `ExecutionConfig.scriptDrivenPlanning`'s doc comment in `cli/src/config/model.ts` adds the improvement observations to what the key drives by script.
- [ ] **The suite.** `OFF_REASON`, the mirror test's expected list, the stub driver's `later` ids and the ledgers with every driver entry done carry `Do`. Two cases: `Ds` done and `Do` open launches the driver, then the engine session; `Do` done with `Dc` and `D` open, and no answered park waiting, leaves the driver off with the new reason, replacing the case that expected that for `Do` open.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes, its mirror test and its off-reason test among the cases.
- `git grep -n "the Run gates phase and the branch statistics are all done" -- cli` prints nothing.
