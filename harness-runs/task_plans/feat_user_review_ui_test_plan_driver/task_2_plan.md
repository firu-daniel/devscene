### Task 2 — Name the update's ledger entry and read the parks of one round

**Goal:** Give the flow host the ledger entry `RU` as a constant it can tick, and a reader that returns the questions one round's UI-test plan update raised, and no others.

**Where this task stops.** It writes no park and decides nothing about an answer. Task 6 writes the parks with the line defined here, and Task 7 decides which answers the writer gets.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/ui_test_plan_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/tests/test_ui_test_plan_parks.py` (new), `tests/test_entry_ticks.py` (new), `tests/test_ledger.py`, `tests/test_commit_points.py`

**Work:**

- [ ] `ledger.py`: `UI_TEST_PLAN_ENTRY: Final = "RU"`, beside `FIX_IMPLEMENTATION_ENTRY`.
- [ ] `commit_points.py`: `flip_ledger_entry` also takes `RU`. Its docstring and its `ValueError` text name the entry.
- [ ] `entry_ticks.py`: `PUSH_PROBLEMS` gains `RU`, `A UI-test plan commit could not be pushed`. `tick_entry` and `report_push` take a keyword `phase`, default `D`, which opens their two lines in place of the fixed `D`. Every existing caller keeps its exact lines.
- [ ] `ui_test_plan_parks.py`: `UI_TEST_PLAN_PARK_LINE: Final = "UI-test plan update: user-review round {number}"`. `read_update_pairs(repo_root, state_dir, branch, flow, number)` returns the answered pairs, top level and `answered/` together, whose `Raised by: ` text opens with `<flow> ` and whose question file has a line equal to that text for `number`. Where an index sits in both places, the top-level pair wins; order is ascending index. `read_open_update_parks(…)` returns the open top-level questions by the same test.
- [ ] The suites: a pair of another flow, of another round (round 1 against round 11 included), of an engine session, and one without the line are each left out; a trailing CR is accepted; an archived pair is returned; no answer file is opened. `test_entry_ticks.py` holds the default lines and one with another `phase`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_parks.py` passes, and so do `tests/test_entry_ticks.py`, `tests/test_ledger.py` and `tests/test_commit_points.py`, each run the same way.
- The new module's docstring says that no bash reader of the line exists.
