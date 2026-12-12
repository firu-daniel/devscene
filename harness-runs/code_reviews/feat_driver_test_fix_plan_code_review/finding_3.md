### 3. `devscene-flow-host/README.md` still describes the Run gates host as it stood before this branch

**File:** `devscene-flow-host/README.md` — three sites:
- `## The layers`, the `host` row — "`resolve_gate_round`, `GateRound` and `TASK_GATE_KEY` (`host/gate_rounds.py`)"
- `## What it reads, answers and keeps`, the `host` bullet — "into a `GateRound(number, arm)` of arm `run`, `answer` or `fix`"
- **Check 14.** — "requires a node running one of the commit functions `commit_ledger`, `commit_entry`, `flip_row_entry`, `commit_review`, `flip_review_entry`, `commit_questions` or `flip_meta_entry` to declare `landed_wrong`"

This branch adds two `host` modules and widens two others, and the README's catalogue of the `host` layer does not follow:

- The `host` row under `## The layers` lists every public name of the `host` layer with its module. It names neither new module: `host/gates_dispatch.py` (`GatesPromptBuilder`, `GatesExecutor`, `GatesMemory`) and `host/gates_parks.py` (`gates_park`, `GatesPark`, `gates_template`). It also lacks `MAX_GATE_ROUNDS` beside `resolve_gate_round`, `GateRound` and `TASK_GATE_KEY`, and `COMMIT_TEST_FIX_PLAN` beside `RunGatesFunctions`.
- The `host` bullet under `## What it reads, answers and keeps` still says `resolve_gate_round` returns *"a `GateRound(number, arm)`"*. `GateRound` now carries `pairs` too (`host/gate_rounds.py`). The bullet also has no clause for the two new modules, while it gives one to every sibling module (`host/run_gates.py`, `host/run_gates_run.py`, …).
- **Check 14.** lists the commit functions that owe a `landed_wrong` edge. `tests/core_agreement.py` → `_OWED_PARK` now also holds `COMMIT_TEST_FIX_PLAN`, and the module docstring says so (*"or `host/run_gates.py` → `COMMIT_TEST_FIX_PLAN`, owes a `LANDED_WRONG_OUTCOME` edge"*), but the README paragraph that describes the check does not.

This branch edited this README for **Check 11.** only. Round 1 of the task-plan review raised the first two sites as Should Fix item 2 (`harness-runs/task_plan_reviews/feat_driver_test_fix_plan/review_1.md`), and round 2 carried them forward as a lead for this review. These are sentences that describe the package and are now incomplete or false. No step a reader follows fails, so this is a Should Fix.

**Fix:** edit `devscene-flow-host/README.md` only.

1. In the `## The layers` `host` row, change `` `resolve_gate_round`, `GateRound` and `TASK_GATE_KEY` (`host/gate_rounds.py`) `` to `` `resolve_gate_round`, `GateRound`, `TASK_GATE_KEY` and `MAX_GATE_ROUNDS` (`host/gate_rounds.py`) ``. Change `` `RunGatesFunctions`, `RUN_GATES_FUNCTIONS` and `RUN_GATES_EXEMPT` (`host/run_gates.py`) `` to `` `RunGatesFunctions`, `RUN_GATES_FUNCTIONS`, `RUN_GATES_EXEMPT` and `COMMIT_TEST_FIX_PLAN` (`host/run_gates.py`) ``. Immediately after the `` `run_gates_row`, `RunGatesRequest` and `RunGatesOutcome` (`host/run_gates_run.py`) `` item, insert `` `GatesPromptBuilder`, `GatesExecutor` and `GatesMemory` (`host/gates_dispatch.py`), `gates_park`, `GatesPark` and `gates_template` (`host/gates_parks.py`), ``.
2. In the `## What it reads, answers and keeps` `host` bullet, change *"into a `GateRound(number, arm)` of arm `run`, `answer` or `fix`, reading no record itself"* to *"into a `GateRound(number, arm, pairs)` of arm `run`, `answer` or `fix`, `pairs` being the answer pairs naming the index on the `answer` arm and `()` on the others, reading no record itself"*. After the `host/run_gates_run.py` clause, add: *"; `host/gates_dispatch.py` builds the `write`, `revise` and `arch` prompts from the core's G.2 headings and maps the writer's and the gate's returns; `host/gates_parks.py` renders the Phase G park texts from `host/gates_templates/`"*.
3. In **Check 14.**, change *"`commit_questions` or `flip_meta_entry` to declare `landed_wrong`"* to *"`commit_questions`, `flip_meta_entry` or `commit_test_fix_plan` to declare `landed_wrong`"*.

This fix edits no test file, so it runs no test. The full suite runs in the Run gates phase.
