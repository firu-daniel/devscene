### Task 6 — Launch the run driver while the digest entry is open

**Goal:** Make the watcher take the driver on a launch whose only work left for it is the clarification digest. Without this, a run stopped between the observations and the digest would give the digest to an engine session.

**Depends on:** Task 5, which declares `CLARIFICATION_DIGEST_ENTRY: Final = "Dc"` in `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. This task's mirror test reads that line.

**The ids this task writes in fixtures.** The task ledger's Phase D entries, in order: `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest, `D` completion check. The driver owns `Ds`, `Do` and `Dc`.

**Where this task stops.** The driver itself hands off at an open entry it does not own, so the watcher does not test `Dd`. `docs/watcher.md` quotes the reason string and is Task 15's. The copy under `scripts/` is re-rendered after the merge.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/src/config/model.ts`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] **The mirror.** `PLANNING_DRIVER_REVIEW_ENTRIES` becomes `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc`. Its comment and the header's paragraph on the ready test name `CLARIFICATION_DIGEST_ENTRY` and the clarification-digest row.
- [ ] **The off reason.** It becomes `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics, the improvement observations and the clarification digest are all done, so none is pending`.
- [ ] **The model comment.** `HarnessExecution.scriptDrivenPlanning`'s doc comment in `cli/src/config/model.ts` adds the clarification digest to what the key drives by script.
- [ ] **The suite.** `OFF_REASON`, the mirror test's name, message and expected list, and the ledgers with every driver entry done carry `Dc`. Two cases: `Do` done and `Dc` open launches the driver, then the engine session; `Dc` done with `D` open, and no answered park waiting, leaves the driver off with the new reason, replacing the case that expected that for `Dc` open. The header names the entry.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes, its mirror test and its off-reason test among the cases.
- `git grep -n "the branch statistics and the improvement observations are all done" -- cli` prints nothing.
