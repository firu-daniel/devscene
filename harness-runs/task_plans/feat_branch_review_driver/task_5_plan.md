### Task 5 — Launch the run driver while `Bg`, `Bm` or `C` is pending

**Goal:** The watcher launches `devscene-run-driver` while the branch review row has work left, as it already does for the implemented-branch reviews. A launch for a ledger whose `Bg`, `Bm` or `C` is `[ ]` takes the driver. The driver's hand-off then reads `next: C2g`.

**Depends on:** Task 4, which names `BRANCH_REVIEW_ENTRIES = ("Bg", "Bm")` and `CODE_REVIEW_ENTRY = "C"` in `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. The mirror test below reads those two names from that file's text. This task ships after Task 4, against the configured layer order, for that reason.

**What a pending review question looks like to the watcher.** A review question the driver raises is a park whose `Raised by:` line ends in ` (script-driven planning)`: `PLANNING_DRIVER_RAISED_BY_SUFFIX`, the mirror of `devscene-flow-host/src/devscene_flow_host/host/run_records.py` → `RAISED_BY_SUFFIX`. `planning_driver_answered_park` therefore already relaunches the driver once it is answered, and `Bg` stays `[ ]` across that park. Neither function changes.

**Where this task stops.** It changes the watcher's entry list, its documented READY rule and off reason, their test, and the configuration model's one-line doc comment. These belong to other tasks:
- the row that owns these entries: Tasks 15 and 19;
- `docs/watcher.md`: Task 22;
- the schema description and `docs/config.md`: Task 21.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` → `PLANNING_DRIVER_REVIEW_ENTRIES` and its comment, the header's `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.` READY bullet, and `planning_driver_ready`'s `PLANNING_DRIVER_OFF_REASON` text
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/src/config/model.ts` → the `scriptDrivenPlanning` field's doc comment

**Work:**

- [ ] `autonomous-watcher.sh`:
  - `PLANNING_DRIVER_REVIEW_ENTRIES="A1.5g A1.5f A2g A2f Bg Bm C"`. Its comment names the mirror as `records/ledger.py` → `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`, `BRANCH_REVIEW_ENTRIES` then `CODE_REVIEW_ENTRY`, the entries the review rows and the branch review row of `host/phases.py` → `PHASE_TABLES` own.
  - The header READY bullet's list becomes *"an implemented-branch review or the branch review (`A1.5g`, `A1.5f`, `A2g`, `A2f`, `Bg`, `Bm`, `C` — …)"*.
  - The off reason becomes `the ledger's planning, Phase A, the implemented-branch reviews and the branch review are all done, so none is pending`.
- [ ] `watcher-planning-driver.test.mjs`, the mirror case *"the watcher's review entries are the flow host's …"*: read the four constants from `records/ledger.py`'s text — the two tuples and `BRANCH_REVIEW_ENTRIES`, then the string `CODE_REVIEW_ENTRY` — and assert the watcher's value is their ids joined by one space, in that order. Rename the case to name all four, and keep its failure message's *"edit both together"* remedy. Update the file's header sentence that states the list.
- [ ] Same file: the cases that plant a ledger with the review entries resolved, so as to exercise another route — the answered-pair case, and the off-reason case — now also plant `Bg`, `Bm` and `C` `[x]`. They then still exercise the route they name. The off-reason case asserts the new reason text literally. Keep the answered-pair case's name byte-identical, since `docs/watcher.md` quotes it.
- [ ] Same file: add one case. A ledger with planning, `A` and every implemented-branch review entry resolved and `Bg` `[ ]` launches the driver, and the same ledger with `C` `[ ]` and `Bg`, `Bm` `[x]` launches it too. Build each through the suite's existing planting helpers.
- [ ] `cli/src/config/model.ts`: the `scriptDrivenPlanning` doc comment's *"drives the task engine's planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2)"* becomes *"… the implemented-branch reviews (Phases A1.5 and A2) and the branch review and its fixes (Phases B and C)"*. This is the condensed one-line copy of the schema description Task 21 restates.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the new case included.
- `grep -n 'PLANNING_DRIVER_REVIEW_ENTRIES=' cli/templates/scripts/autonomous-watcher.sh` prints exactly one line, ending `Bg Bm C"`.
