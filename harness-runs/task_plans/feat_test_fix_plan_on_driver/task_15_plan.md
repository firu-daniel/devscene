### Task 15 — Bring `devscene-flow-host/README.md` up to the grown Run gates row

**Goal:** The package README describes the Run gates row as it now is:
- its G.2 dispatch nodes and their prompts;
- the new modules and public names;
- the function table's six functions;
- checks 7, 10, 11 and 14 as Task 10 changed them.

**Depends on:** Tasks 4–13. The names the README states:
- `records/test_fix_plans.py` → `test_fix_findings_dir`, `test_fix_review_folder`;
- `records/gate_lane.py` → `gate_log_path`, `earlier_gate_logs`;
- `host/gate_rounds.py` → `MAX_GATE_ROUNDS`, `GateAnswerPair`, `gate_answer_pairs`;
- `host/fix_plan_prompts.py` → `FixPlanPromptBuilder`, `FixPlanMemory`, with the templates under `host/gate_templates/`;
- `host/fix_plan_executor.py` → `FixPlanExecutor`;
- `host/gate_parks.py` → `gate_park`, `GatePark`, `WRITER_ORIGIN`, `GATE_ORIGIN`, `is_gate_park_raiser`;
- `host/run_gates.py` → `RUN_GATES_FUNCTIONS` binding `resolve_gate_round`, `run_gate_round`, `commit_fix_plan`, `route_fix_plan`, `flip_run_gates` and `push_branch`.

**Where this layer stops.** This package's README only. `docs/` is Task 17's, and the core and `AUTONOMOUS_FLOW.md` are Task 3's. State each fact once and cite the module that owns it.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **`## The layers` → the `host` row.** Add the new public names after `RunGatesFunctions, RUN_GATES_FUNCTIONS and RUN_GATES_EXEMPT`, each with its module in the row's existing form. Add the `records` names to the `records` row and its bullet where that row lists `records/test_fix_plans.py` and `records/gate_lane.py`.
- [ ] **The `host` bullet** (opening *"`host`: `host/phases.py` holds the phase and setup tables"*):
  - `host/gate_rounds.py` also names `MAX_GATE_ROUNDS` and the answer pairs;
  - `host/fix_plan_prompts.py` builds G.2's prompts from `host/gate_templates/`;
  - `host/fix_plan_executor.py` reads the writer's and gate's returns and clears an untracked draft before `write`;
  - `host/gate_parks.py` composes G.2's parks;
  - `host/run_gates.py` also commits the plan and routes it;
  - `host/run_gates_run.py` now dispatches agent sessions.
- [ ] **Check 10, Checks 7, 16 and 17, Check 11, Check 14:**
  - **Check 10:** not run for `task_run_gates`, whose prompts are `host/gate_templates/`'s.
  - **Check 7:** for `task_run_gates`, every `` `>= <N>` `` under `### G.2 Write and review the test fix plan`.
  - **Check 11:** the table binds six functions; drop *"That graph has no dispatch node, so checks 6, 7 and 10 compare nothing for it."*
  - **Check 14:** `commit_fix_plan` joins the commit functions owing `landed_wrong`.
  - Also the paragraph after *Checks 7, 16 and 17* that lists what `tests/test_review_literals.py` holds: add one sentence naming `tests/test_run_gates_agreement.py`'s new holds (templates, heartbeats, `MAX_GATE_ROUNDS`, the two `## Setup` paths, the park origins).
- [ ] **The boundary time check paragraph, and the two log statements.**
  - The boundary time check paragraph gets one clause: the Run gates row's dispatches are budgeted under `EverySet` like any set, and only `run_gate_round` is exempt.
  - The `## What it reads, answers and keeps` bullet that lists each row's narration (*"the Run gates row's `[gates-drive] ` narration — among it the gate round's `[G · gates · round <j>]` lines"*) adds G.2's `[G · test-fix-plan · …]` heartbeats (`host/fix_plan_executor.py`).
  - `## The command line`'s `--log` row gets the same addition after *"the gate round's `[G · gates · round <j>]` heartbeat lines"*.

**Verification:**

- `git grep -n -F "That graph has no dispatch node" -- devscene-flow-host/README.md` prints nothing.
- `git grep -n -F "commit_fix_plan" -- devscene-flow-host/README.md` finds the Check 11 and Check 14 paragraphs.
- Every backticked symbol the edit adds is defined in the module it is attributed to. Check by grepping each module for the name.
