# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Adding the flow to `LOOP_FLOWS` breaks a suite no task edits** — `task_4_plan.md`.
   `devscene-flow-host/tests/test_run_gates_agreement.py` imports `LOOP_FLOWS` from `core_agreement.py`. Two of its cases build a map over every flow of that set and compare it with a literal that names seven flows: `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow` and `test_a_landed_park_point_advances_in_every_loop_flow_and_here`. With `user_review_interactive_test_fixes` in the set, both maps have an eighth key and both cases fail. No per-task file names this suite. Confirmed by reading; not run.
   **Raised against:** "Add the flow to `CORE_FOR_FLOW` with `plugin/instructions/unit_loop_core.md`, to `LOOP_FLOWS`, and to `_FUNCTION_TABLES`"
   **Must hold:** The task that adds the flow to `LOOP_FLOWS` also brings every suite that compares a literal with that set in line, and lists it in `### Targets`.
   **Class:** Wrong build
   **Failure:** If the implementer adds the flow to `LOOP_FLOWS` as the first Work bullet states, then the two named cases of `test_run_gates_agreement.py` fail, and no task of the plan corrects them.
   **Fix:** In `task_4_plan.md`, add `devscene-flow-host/tests/test_run_gates_agreement.py` to `### Targets`. Have the first Work bullet add `"user_review_interactive_test_fixes"` to the literals of both cases, with `escalates` in the first and `advances` in the second, as `user_review_fixes` has them. Name the file in the first Verification bullet.

2. **A Verification search of the task finds a file the task does not edit** — `task_4_plan.md`.
   The search covers the whole of `devscene-flow-host`, which includes `devscene-flow-host/README.md`. Its passage "**What it reuses.** The task run's `ObservationsFunctions` …" on a round's improvement observations says that the agreement checks hold the graph to `plugin/instructions/improvement_observations_instructions.md`. The README is Task 16's, twelve tasks later, and not among this task's targets.
   **Raised against:** "`git grep -n "improvement_observations_instructions" -- devscene-flow-host` prints nothing."
   **Must hold:** Every Verification bullet of the task can be met by editing the task's own targets, and one named task corrects the README's sentence.
   **Class:** Wrong build
   **Failure:** If the implementer runs that search after doing every Work bullet, then it prints the line of `devscene-flow-host/README.md`, so the task cannot meet its own Verification without editing a file outside its targets.
   **Fix:** In `task_4_plan.md`, narrow the search to `devscene-flow-host/tests devscene-flow-host/src`. In `task_16_plan.md`, name that sentence in the Work bullet on the observations of a round: the checks now hold both observations graphs to `plugin/instructions/autonomous_pause_and_ledger.md`. Add a search for `improvement_observations_instructions` over `devscene-flow-host/README.md` to its Verification.

3. **A Verification bullet rules out a citation that exists and that no task changes** — `task_20_plan.md`.
   The task removes `### 2.2` and `### 2.5` of `autonomous_pause_and_ledger.md`. `docs/sandbox-verification.md` cites both: row AP5 names `autonomous_pause_and_ledger.md` §2.2, and rows F6, BG1 and BG5 name §2.5. The file is a dated record with the disposition `no-change` in register row 25, so Tasks 21 to 25 do not change it, and the bullet's exceptions do not name it.
   **Raised against:** "finds no citation outside the files Tasks 21 to 25 change, the fixes fork and two comments in `cli/test/flow-walker-ui-and-reentry.test.mjs`"
   **Must hold:** The bullet's exceptions cover every citation that stays, dated records included.
   **Class:** Wrong build
   **Failure:** If the implementer runs the search for §2.2 and §2.5 over `docs`, then it finds `docs/sandbox-verification.md`, which the bullet does not allow and the plan forbids changing, so the task cannot meet its own Verification.
   **Fix:** In `task_20_plan.md`, add the dated records under `docs/` to the bullet's exceptions, naming `docs/sandbox-verification.md`. Correct the exception for `cli/test/flow-walker-ui-and-reentry.test.mjs` as well: only its comment on §2.5 names a removed section, while the other names §1.5, which stays.
