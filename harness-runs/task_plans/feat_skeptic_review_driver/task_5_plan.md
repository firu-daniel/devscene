### Task 5 — Launch the run driver while `C2g`, `C2m` or `C2f` is pending

**Goal:** The watcher launches `devscene-run-driver` while the skeptic review row has work left, as it already does for the branch review row. A launch for a ledger whose `C2g`, `C2m` or `C2f` is `[ ]` takes the driver; the driver's hand-off then reads the next open entry, `E` or `G`.

**Depends on:** Task 4, which names `SKEPTIC_REVIEW_ENTRIES: Final = ("C2g", "C2m", "C2f")` on one line of `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. The mirror test below reads that name from that file's text. This task ships after Task 4, against the configured layer order, for that reason.

**What a pending review question looks like to the watcher.** A review question the driver raises — on `FAIL` after the index's commit and push, or on `PASS` with nothing committed — is a park whose `Raised by:` line ends in ` (script-driven planning)`: `PLANNING_DRIVER_RAISED_BY_SUFFIX`, the mirror of `devscene-flow-host/src/devscene_flow_host/host/run_records.py` → `RAISED_BY_SUFFIX`. `planning_driver_answered_park` therefore already relaunches the driver once it is answered, and `C2g` stays `[ ]` across that park. Neither function changes.

**Where this task stops.** It changes the watcher's entry list, its documented READY rule and off reason, their test, and the configuration model's one-line doc comment. These belong to other tasks; do not edit their files:
- the row that owns these entries: Tasks 8 and 14;
- `docs/watcher.md`: Task 17;
- the schema description and `docs/config.md`: Task 16.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` → `PLANNING_DRIVER_REVIEW_ENTRIES` and its comment, the header's READY bullet under `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT`, and `planning_driver_ready`'s ledger-done `PLANNING_DRIVER_OFF_REASON` text
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/src/config/model.ts` → the `scriptDrivenPlanning` field's doc comment

**Work:**

- [ ] `autonomous-watcher.sh`:
  - `PLANNING_DRIVER_REVIEW_ENTRIES="A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f"`. Its comment names the mirror as `records/ledger.py` → `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`, `BRANCH_REVIEW_ENTRIES`, `CODE_REVIEW_ENTRY` then `SKEPTIC_REVIEW_ENTRIES`, the entries the review rows, the branch review row and the skeptic review row of `host/phases.py` → `PHASE_TABLES` own.
  - The header READY bullet's list becomes *"an implemented-branch review, the branch review or the skeptic review (`A1.5g`, `A1.5f`, `A2g`, `A2f`, `Bg`, `Bm`, `C`, `C2g`, `C2m`, `C2f` — …)"*, its mirror sentence naming the skeptic review row too.
  - The ledger-done off reason becomes `the ledger's planning, Phase A, the implemented-branch reviews, the branch review and the skeptic review are all done, so none is pending`.
- [ ] `watcher-planning-driver.test.mjs`, the mirror case *"the watcher's review entries are the flow host's …"*: also read `SKEPTIC_REVIEW_ENTRIES` from `records/ledger.py`'s text through the case's `owned` helper, and assert the watcher's value is the five constants' ids joined by one space, in the order above. Rename the case to name all five, keep its *"edit both together"* remedy, and update the constant holding the expected off-reason text (it is asserted literally).
- [ ] Same file: `phaseADoneLedger` takes marks for `C2g`, `C2m` and `C2f` too, open by default. The cases that plant every review resolved so as to exercise another route — the answered-pair cases and the off-reason case, through `REVIEWS_DONE_LEDGER` — now also plant `C2g`, `C2m` and `C2f` `[x]`, so they still exercise the route they name. Keep each case's name byte-identical: `docs/watcher.md` quotes them. Update the helper's and the constant's doc comments.
- [ ] Same file: add one case. A ledger with planning, `A`, every implemented-branch review entry and `Bg`, `Bm`, `C` resolved and `C2g` `[ ]` launches the driver; the same ledger with `C2g`, `C2m` `[x]` and `C2f` `[ ]` launches it too. Build each through the suite's existing planting helpers.
- [ ] `cli/src/config/model.ts`: the `scriptDrivenPlanning` doc comment's *"… and the branch review and its fixes (Phases B and C)"* becomes *"…, the branch review and its fixes (Phases B and C) and the skeptic review and its fixes (Phase C2)"*. It is the condensed one-line copy of the schema description Task 16 restates.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the new case included.
- `grep -n 'PLANNING_DRIVER_REVIEW_ENTRIES=' cli/templates/scripts/autonomous-watcher.sh` prints exactly one line, ending `C2g C2m C2f"`.
