### Task 2 — Take the docs entry in the watcher's driver check and describe the driver's list

**Goal:** Make the watcher's driver-ready check count an open `Dd`, as it counts every other entry a driver row owns, and correct the two descriptions in this layer of what the driver does.

**Background.** The run driver gains a row, flow `task_docs_survey`, that owns the ledger entry `Dd`: it surveys the branch, commits the target list and hands off at `Dd` when there are documents to write. The row is Task 11's. The self-adopted `scripts/autonomous-watcher.sh` is Task 15's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts`

**Work:**

- [ ] `autonomous-watcher.sh`: set `PLANNING_DRIVER_REVIEW_ENTRIES="A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Dd Ds Do Dc D"`. In the comment above it name `DOCS_ENTRY` after `RUN_GATES_ENTRY` and the docs-survey row after the Run gates row. In the header's READY paragraph (the one listing `` `G`, `Ds`, `Do` ``) add the docs survey, `` `Dd` `` and the docs-survey row at the same places.
- [ ] `autonomous-watcher.sh` → `PLANNING_DRIVER_OFF_REASON`: add `the docs survey` after `the Run gates phase`, and make the same change to `OFF_REASON` in `cli/test/watcher-planning-driver.test.mjs`, which asserts the watcher's literal byte for byte.
- [ ] `watcher-planning-driver.test.mjs`: in the case that holds the watcher's review entries to the flow host's constants, add `single('DOCS_ENTRY')` after `single('RUN_GATES_ENTRY')`, and `DOCS_ENTRY` in its title and message; `records/ledger.py` already declares it. Then add a case beside `G done, Dd skipped and Ds open…`: every entry resolved but `Dd`, no answered pair waiting, so the driver is launched. It fails without the new id, because `Dd` is then the only open entry.
- [ ] `docs_catalog/README.md`: the target list is written by the docs phase. Add that, where the run driver is on (`execution.scriptDrivenPlanning`), the driver writes and commits a delivery run's section after its survey, and the engine session continues from it.
- [ ] `cli/src/config/model.ts`, the doc comment of `scriptDrivenPlanning`: in "Phase D's branch statistics, improvement observations, …", put "docs survey and its target list," before "branch statistics".

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the new case included.
- `grep -n "G Ds Do Dc D" cli/templates/scripts/autonomous-watcher.sh` prints nothing.
