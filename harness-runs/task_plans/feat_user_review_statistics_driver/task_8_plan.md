### Task 8 — Create a round's closing entries in the flow host's ledger, and name the one it owns

**Goal:** Make a round ledger the run driver writes carry the five closing entries, with the docs entry seeded by its flag, and give the round's statistics entry a constant the driver can flip.

**Depends on:** Task 4, whose template block this task copies. After `RG.`, the round's lines are, in order, in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **User-review engine**:

```
- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] R5. Round complete (completion check passed; the Done summary follows)
```

**Where this task stops.** No row owns `R5s` yet: Task 10 builds the runner and Task 13 adds the row. Task 9's `StatisticsFunctions` ticks `R5s` through `flip_ledger_entry`, which refuses an id outside `_FLIPPABLE_ENTRIES`. The suites that plant their own round ledgers are Task 12's and Task 13's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_ledger_creation.py`
- `devscene-flow-host/tests/test_user_review_setup_drive.py`

**Work:**

- [ ] **The constant.** `REVIEW_STATISTICS_ENTRY: Final = "R5s"` in `records/ledger.py` directly after `USER_REVIEW_RUN_GATES_ENTRY`, with the comment form its neighbours use: *"The round's post-user-review statistics entry's id in the same template: "- [ ] R5s. Post-user-review statistics resolved …"."*
- [ ] **The flip.** `REVIEW_STATISTICS_ENTRY` joins `_FLIPPABLE_ENTRIES` in `host/commit_points.py`, after `USER_REVIEW_RUN_GATES_ENTRY`. The refusal text ends `… R3, RU, RG or R5s, not '<entry>'`, and the module docstring's `flip_ledger_entry` sentence names the round's statistics entry `R5s` (`REVIEW_STATISTICS_ENTRY`).
- [ ] **The template and its seeding.** `ledger_templates/user_review.md` becomes the §1.3 round block byte for byte. `SEEDED_BY_PHASE["user_review"]` gains `"docs": ("R5d",)`. The docstring's `SEEDED_BY_PHASE` rule says that in the user-review engine `phases.docs` reaches `R5d`.
- [ ] **The record tests.**
  - `test_ledger_creation.py`: the all-off round ledger carries the five closing lines with `R5d` `[-]`. One new case renders a round with `docs` `true` and finds `R5d`, `R5s`, `R5o`, `R5c` and `R5` in that order, each `[ ]`. The round's mark-order assertion becomes `R0, R1, R2, R3, RU, R4, RG, R5d, R5s, R5o, R5c, R5`. The test that holds the round template file to the §1.3 block passes.
  - `test_ledger.py`: the planted user-review ledger and its expected entries carry the five ids, and the constant is asserted.
  - `test_commit_points.py`: the two refusal texts, and one case that flips `R5s` and leaves `R5` open.
    - **Deviations from plan:** The file holds three refusal-text assertions, not two: `test_an_unknown_entry_is_refused`, `test_an_unknown_review_entry_is_refused` and `test_the_qa_entry_is_still_refused`. All three now end `… RU, RG or R5s, not '<entry>'`.
    - **Deviations from plan:** In `test_ledger_creation.py` → `test_the_qa_switches_seed_a_round_ledger`, each case's expected `[-]` list gains `R5d`: the cases render with `docs` `false`, which now seeds `R5d`.
- [ ] **The setup drive's ledger.** In `test_user_review_setup_drive.py`, the case asserting the written ledger's entry lines gains the five closing lines, `R5d`'s mark being the one the fixture's `phases.docs` seeds. Compare each line's mark and whole id, for example `line[:9]` or the id read up to its `.`, so `R5d` and `R5` are told apart.

**Verification:**

- The four edited test files pass, each run on its own.
- Every expected ledger line is a literal in the test, never read from the template.
- `git diff devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md` is empty.
