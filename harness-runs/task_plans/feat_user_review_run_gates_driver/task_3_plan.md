### Task 3 — Read the parks of one round's Run gates

**Goal:** Give the flow host a reader that returns the questions one round's Run gates raised, answered and open, and no others, by the same rule the UI-test plan update's parks are already read by.

**Where this task stops.** It writes no park and decides nothing about an answer. Task 6 writes every park of the round with the line defined here, and Task 7 decides which answers the drive uses and consumes.

**Why a round line.** One clarification folder serves every round of a branch and its task run. The task run's Run gates row finds its parks by their raiser alone (`host/row_walk.py` → `open_park_nodes`, `park_once`). Done that way here, an earlier round's unanswered question would hold every later round, and its answer would reach the wrong round.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/round_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ui_test_plan_parks.py`
- `devscene-flow-host/tests/test_round_parks.py` (new), `tests/test_ui_test_plan_parks.py`

**Work:**

- [ ] `round_parks.py`: `RUN_GATES_PARK_LINE: Final = "Run gates: user-review round {number}"`. `read_round_pairs(repo_root, state_dir, branch, flow, line)` returns the answered pairs, top level and `answered/` together, whose `Raised by: ` text opens with `<flow> ` and whose question file has a line, a trailing CR stripped, equal to `line`. Where an index sits in both places the top-level pair alone is considered; order is ascending index. `read_open_round_parks(repo_root, state_dir, branch, flow, line)` returns the open top-level questions by the same test, in `read_open_questions` order. Only question files are opened. The docstring says that no bash reader of the line exists.
- [ ] `ui_test_plan_parks.py`: `read_update_pairs` and `read_open_update_parks` call the two new readers with `UI_TEST_PLAN_PARK_LINE` for `number`, and keep their names, signatures, constant and answers. Move the shared rule into `round_parks.py`'s docstring and leave a pointer to it.
- [ ] `test_round_parks.py`: a pair of another flow, of another round (round 1 against round 11 included), of an engine session, of the task run's `task_run_gates`, and one without the line are each left out; a trailing CR is accepted; an archived pair is returned; a pair in both places is returned once, from the top level; no answer file is opened.
- [ ] `test_ui_test_plan_parks.py`: its cases still pass unchanged; add none unless one fails for a reason this task introduced.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_round_parks.py` passes, and so does `tests/test_ui_test_plan_parks.py`, run the same way.
- `grep -rn "def _is_updates" devscene-flow-host/src` finds nothing: the test lives in `round_parks.py` alone.
