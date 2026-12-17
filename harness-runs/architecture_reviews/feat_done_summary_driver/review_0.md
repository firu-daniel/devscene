# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_12_plan.md` — the run-complete tick is not added to check 14's owed-park table** (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A function node in a shipped graph*)
   The row requires every commit or push function node of a shipped graph to land with "for a commit or push function its park edges (check 14 `function-park-resumes`), all in `devscene-flow-host/tests/core_agreement.py`". Check 14 enforces this through `devscene-flow-host/tests/core_agreement.py` → `_OWED_PARK`. Every earlier Phase D tick is registered there: `TICK_STATISTICS`, `TICK_OBSERVATIONS` and `TICK_CLARIFICATION_DIGEST` each owe `LANDED_WRONG_OUTCOME`. Task 2's graph gives `tick` (function `tick_run_complete`) a `landed_wrong` → `<ask>` edge, and Task 10 makes `tick_run_complete` a `tick_entry` commit. But Task 12's Work registers the flow only in `CORE_FOR_FLOW` and `_FUNCTION_TABLES`, and extends only "the module docstring's opening list of graphs and check 11's list of tables". Nothing adds `tick_run_complete` to `_OWED_PARK` or to check 14's docstring list. So no agreement check holds the tick's park edge.
   **Raised against:** "Add `RUN_COMPLETE_FLOW: "plugin/instructions/plan_orchestration_instructions_autonomous.md"` to `CORE_FOR_FLOW` and `RUN_COMPLETE_FLOW: RUN_COMPLETE_FUNCTIONS` to `_FUNCTION_TABLES`"
   **Must hold:** `task_12_plan.md` registers the run-complete graph's tick function in check 14's owed-park table, as it registers the other Phase D ticks. Check 14's docstring names that function among the functions owing `LANDED_WRONG_OUTCOME`, and states that `commit_run_summary` owes none because its refusal goes to the tick, as `COMMIT_CLARIFICATION_DIGEST` does.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 12, then `_OWED_PARK` has no entry for `tick_run_complete`, so a later edit that drops the `tick` node's `landed_wrong` edge from `task_run_complete.graph.json` passes `tests/test_core_agreement.py` with no `function-park-resumes` violation.
   **Fix:** In `task_12_plan.md` → Targets and Work for `core_agreement.py`, add these steps:
   - Add `TICK_RUN_COMPLETE: LANDED_WRONG_OUTCOME` to `_OWED_PARK`. Import the tick function's name constant from `host/run_complete_step.py`.
   - In Task 12's **Depends on** for Task 10, name that constant `TICK_RUN_COMPLETE` (and `COMMIT_RUN_SUMMARY`), so the two tasks share one identifier.
   - In the module docstring's check 14 bullet, add `host/run_complete_step.py` → `TICK_RUN_COMPLETE` to the list owing a `LANDED_WRONG_OUTCOME` edge, and `COMMIT_RUN_SUMMARY` to the list that owes none.

2. **`task_8_plan.md` — the new `host/run_complete_park.py` docstring omits what the module leaves out** (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A module under `devscene-flow-host/src/devscene_flow_host/`*; `## Shared code and constants` → *"lists what it leaves out under "Deliberately not covered""*)
   For every new module in this layer, the conventions require "a docstring stating its rule and what it leaves out". Every other new module in this plan specifies both parts: Task 7 `completion_check.py`, Task 9 `summary_script.py`, Task 10 `run_complete_step.py` and Task 11 `run_complete_run.py`. Task 8 specifies only *"The rule:"* for `run_complete_park.py`.
   **Raised against:** "`run_complete_park.py`: a `host` module with a *"The rule:"* docstring."
   **Must hold:** `task_8_plan.md` requires `run_complete_park.py`'s docstring to state its rule under *"The rule:"* and to list what it leaves out under *"Deliberately not covered"*.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 8's Work bullet for `run_complete_park.py`, then the new module's docstring has no *"Deliberately not covered"* part, which `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires of every new module under `devscene_flow_host`.
   **Fix:** In `task_8_plan.md` → Work, change the first bullet to: "a `host` module whose docstring states its rule under *"The rule:"* and lists under *"Deliberately not covered"* what it leaves out: which outcome routes to the park (the graph's), raising and resuming the park (`host/call_failures.py` and the row runner), and the check's predicate (`host/completion_check.py`)."

## Should Fix
1. **`task_10_plan.md` — a fourth private copy of the put-back-to-`HEAD`-and-restage rule** (`.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*, *"Before adding a copy of anything, grep for it"*)
   The rule already has three private copies: `host/run_reports.py` → `_put_back_committed`, `host/clarification_digest_step.py` → `_put_back_committed` and `host/observations.py` → `Observations._put_back_committed`. Task 5 makes the last one public as `put_back`. Task 10's commit path asks for another copy, "mirroring `host/clarification_digest_step.py` → `_commit`, `_not_committed` and `_put_back_committed`". This follows existing precedent, so it is not graded Must Fix. A shared host helper (write `HEAD`'s bytes when tracked; after a ref lock, one no-flip, no-push `commit_artifact` call) would give the rule one owner. That helper could be adopted by the run-complete step at least, with the older copies migrated later.

## Nice to Have
1. **`task_2_plan.md` — the model's doc comment is reworded before the schema's description** (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1). This is a description-only change to an existing key, not a new shape, and the plan states that Task 19 aligns the schema and `docs/config.md`. So the four places disagree only between Task 2's and Task 19's commits. Moving the wording change into Task 19 would remove that gap.
