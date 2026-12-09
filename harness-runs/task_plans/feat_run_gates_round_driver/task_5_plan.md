### Task 5 — Launch the run driver while `G` is pending

**Goal:** Make the watcher take the run driver at a launch or resume whose ledger has `G` open, so Phase G's gate round runs on the driver. Restate the driver's scope in the watcher header, its off reason and the configuration model's doc comment.

**Depends on:** Task 4, which adds `devscene-flow-host/src/devscene_flow_host/records/ledger.py` → `RUN_GATES_ENTRY: Final = "G"`. This task's test reads that module, as it already reads `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`, `BRANCH_REVIEW_ENTRIES`, `CODE_REVIEW_ENTRY` and `SKEPTIC_REVIEW_ENTRIES`. **Ship order:** this `cli` task follows that `devscene-flow-host` task for that reason.

**Where this layer stops.** The driver's own row, its graph and its hand-off are the flow host's (Tasks 9–14). This task changes only the watcher's launch decision and the prose around it. A driver taken while `E` is still open hands off at `E` (Task 14), so adding `G` here never runs the gates before QA.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/src/config/model.ts`

**Work:**

- [ ] **The watcher.**
  - `PLANNING_DRIVER_REVIEW_ENTRIES` becomes `"A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G"`. Its comment adds `RUN_GATES_ENTRY` to the mirrored names, after `SKEPTIC_REVIEW_ENTRIES`, and says the Run gates row joins the rows of `host/phases.py` → `PHASE_TABLES` it mirrors.
  - In the header's READY paragraph, extend the list to *"… the branch review, the skeptic review or the Run gates phase (`A1.5g`, … `C2f`, `G` — …)"*.
  - In `planning_driver_ready`, the all-done `PLANNING_DRIVER_OFF_REASON` becomes `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review and the Run gates phase are all done, so none is pending`.
  - `planning_driver_review_pending` needs no change: it already matches `- [ ] <id>.` per id, and the template's line is `- [ ] G.      Run gates passed …`.
- [ ] **`cli/test/watcher-planning-driver.test.mjs`.**
  - The mirror case holds the watcher's list to the flow host's entries in order, with `RUN_GATES_ENTRY` read from `records/ledger.py` last.
  - Add a case: a ledger whose only `[ ]` implementation entries are `G` and `D` takes the driver.
  - Add a case: a ledger with `G` `[x]` and only `D` open is off, with the new reason quoted exactly.
  - **Deviations from plan:** The plan did not name the existing off case (`… and no answered pair the driver raised waits: the driver is not launched`). Its `REVIEWS_DONE_LEDGER` left `G` open, so with `G` in the list it would have taken the driver. `phaseADoneLedger` now takes `E` and `G` marks, and `REVIEWS_DONE_LEDGER` resolves both, leaving only `D` open. The new `BEFORE_GATES` marks feed the two new cases. **Assumption:** `E` is marked `x` rather than `-` in these ledgers. Either value resolves it for the watcher, so this is reversible.
- [ ] **`cli/src/config/model.ts`.** The `scriptDrivenPlanning` doc comment gains *"and Phase G's gate round (the round's launch, wait and `G` tick)"* after *"the skeptic review and its fixes (Phase C2)"*, kept to one sentence. The schema description and `docs/config.md` row are Task 16's: the four places are one contract (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1), and this branch changes only their descriptions.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, including the two new cases and the mirror case with `G`.
- `grep -n 'PLANNING_DRIVER_REVIEW_ENTRIES=' cli/templates/scripts/autonomous-watcher.sh` prints the one assignment ending `C2f G"`.
