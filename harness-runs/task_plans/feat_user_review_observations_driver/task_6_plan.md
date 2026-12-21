### Task 6 — Name the round's observations entry and let the driver flip it

**Goal:** Give the round's improvement-observations entry `R5o` a constant the flow host imports, and let `flip_ledger_entry` tick it, so a round's observations commit can carry `--flip R5o` and a tick alone can flip it.

**The entry, as the round template in `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md` writes it:** `- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)`, after `R5s.` and before `R5c.`. The template does not change.

**Where this task stops.** No row owns `R5o` yet: Task 10's `ObservationsFunctions` ticks it, Task 11's runner walks the row, and Task 13 adds it to the phase table.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] **The constant.** `REVIEW_OBSERVATIONS_ENTRY: Final = "R5o"` in `records/ledger.py`, directly after `REVIEW_STATISTICS_ENTRY`, with the comment form its neighbours use: *"The round's improvement-observations entry's id in the same template: "- [ ] R5o. Improvement observations resolved …"."*
- [ ] **The flip.** `REVIEW_OBSERVATIONS_ENTRY` joins `_FLIPPABLE_ENTRIES` in `host/commit_points.py`, after `REVIEW_STATISTICS_ENTRY`. The refusal text ends `… R3, RU, RG, R5s or R5o, not '<entry>'`. The module docstring's `flip_ledger_entry` sentence names the round's improvement-observations entry `R5o` (`REVIEW_OBSERVATIONS_ENTRY`) after the round's statistics entry.
- [ ] **The tests.** `test_ledger.py` asserts the constant's value. In `test_commit_points.py`, every assertion of the refusal text ends `… RU, RG, R5s or R5o, not '<entry>'`, and one new case flips `R5o` in a planted round ledger and leaves `R5c` and `R5` open, the rest of each line kept.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger.py` and `… test tests/test_commit_points.py` pass.
- `git grep -n "R5s or R5o, not" -- devscene-flow-host` prints the source line and each test assertion, and `git grep -n "RG or R5s, not" -- devscene-flow-host` prints nothing.
