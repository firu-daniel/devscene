# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` — the new Run gates park text has no place in the module that owns those texts** — cites `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"A responsibility that already has a home does not get a second one."*) and `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (a park body is a template in a `<area>_templates/` directory beside its module, *"named by a `Final` constant"*, with `host/gates_parks.py` → `GATES_TEMPLATE_DIRECTORY` as the cited owner).
   The task adds `host/gates_templates/users_files_park.md` and has `run_gates_row` raise a park with it. `host/gates_parks.py` owns every file in that directory: it holds the template-name `Final`s, the titles and the private `_render`, and returns a `GatesPark(title, body)`. The docstring of `host/run_gates_run.py` lists the park texts under *"Deliberately not covered"* as `host/gates_parks.py`'s. `gates_parks.py` is not in the task's Targets, no Work bullet names it, and no other task touches it.
   **Raised against:** "a refusal is a park raised by `task_run_gates resolve` with the new template, and no walk moves"
   **Must hold:** The template's name constant, its title and its rendering are assigned to `host/gates_parks.py`, and the row only calls it and writes the park.
   **Class:** Broken contract
   **Failure:** If the implementer builds Task 7 from its Targets, then the template name, title and rendering of `users_files_park.md` land in `run_gates_run.py` or `terminal_gates.py`, a second home for Run gates park texts beside `gates_parks.py`.
   **Fix:** Add `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` to Targets, with a Work bullet: a `Final` for `users_files_park.md`, a `Final` title, a function that returns a `GatesPark` from the refusal, and the docstring's rule for it. Add `devscene-flow-host/tests/test_gates_parks.py`, or the suite that already covers that module, to Targets with a case asserting the literal title and body.

2. **`task_16_plan.md` — the planning fork is made to cite the orchestration fork for a phase body** — cites `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` (*"A fork never cites another fork for flow-body content — a phase body, …"*; one outside the sanctioned classes *"is a Must Fix"*).
   `task_plan_writing_instructions_autonomous.md` and `plan_orchestration_instructions_autonomous.md` are two forks. The planning fork names the orchestration fork nowhere today: its step 3 sends the session to *"the calling command's next step"*, and `branch-start-plan-autonomous.md` step 6 loads the other fork. The planned text sends the session from one fork to the other for Phase E. That is none of the classes in `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`: it is no `Override <n>` label, no shared contract, and it does more than say which fork owns a ledger range.
   **Raised against:** "`E`: run the interactive tests as the orchestration fork states, and once `E` is resolved issue the first command again and go on from step 2."
   **Must hold:** `## The session's part` reaches the interactive tests and the closing steps only through the calling command's steps, and names no other fork for a phase's steps.
   **Class:** Broken contract
   **Failure:** If the implementer writes step 3 as planned, then `task_plan_writing_instructions_autonomous.md` cites another fork for the Phase E body, a citation outside the closed list.
   **Fix:** Have step 3 go by the `next:` line to the calling command: on `E`, to its step for the interactive tests, and on a later entry, to its step for the closing steps. In the `branch-start-plan-autonomous.md` bullet, give the command the loop itself: after the interactive tests, with `E` resolved, go back to step 5 and issue the first command again. The command already loads both forks.

3. **`task_17_plan.md` — the orchestration fork is made to send the session back into the planning fork's steps** — cites `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, as item 2.
   `plan_orchestration_instructions_autonomous.md` cites the planning fork today only for `## Ask-vs-assume policy`, which is sanctioned under class (i-b). The planned opening adds a citation of its `## The session's part`, which is a sequence of steps to follow. No task classifies it either: Task 20, which owns `docs/instruction-files.md`, does not touch `### Sanctioned cross-fork anchors`.
   **Raised against:** "Where the core sends Phase E on to Phase G, the session flips `E` and returns to `## The session's part`."
   **Must hold:** The orchestration fork ends its Phase E part by handing back to the calling command, and cites no other fork for the steps that follow.
   **Class:** Broken contract
   **Failure:** If the implementer writes the opening as planned, then `plan_orchestration_instructions_autonomous.md` cites another fork's step list, a citation outside the closed list in `docs/instruction-files.md`.
   **Fix:** Reword the bullet: where the core sends Phase E on to Phase G, the session flips `E` and returns to the calling command, whose steps start the flow host again. Reword the **Depends on** line to match the route Task 16 then gives the command.

## Should Fix
1. **`task_7_plan.md` and `task_17_plan.md` — a `**Verification:**` bullet names test files the task does not edit** — source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4.
   Task 7 names `test_run_gates_run.py` and `test_run_gates_drive.py`; Task 17 names `cli/test/run-gates-park-answer.test.mjs`. Neither bullet asks for a run, and Task 7 says that the run's own gates run them, so no forbidden run follows. Keep the requirement in each (the headless row is unchanged; the row reads `none` and the sentence stays) and drop the file names.
