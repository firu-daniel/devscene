# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_12_plan.md` — the `fixable: 0` park derives its round and index after G.3's commit, so it names the next round's index**
   Task 12 composes every G.2 park with `gate_round: resolve_gate_round(…, TASK_GATE_KEY)` and `index: test_fix_plan_path(…, number)`. That includes `unfixable` at `route`, which the graph reaches only after `commit_plan` and `plan_push` have landed round `j`'s index. At that point the index is tracked, has no readiness entry, has no `Park answer consumed:` line, and no answer names it yet. So `devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py` → `resolve_gate_round` counts it as **complete**: `pending()` requires `pairs_naming` to yield a pair, and none exists before the park is written. It therefore returns `GateRound(j + 1, "run")`. Task 9 then writes `(Run gates, round <j+1>)` and `Test fix plan: <state_dir>/test_fix_plans/<branch>_task_round_<j+1>.md`, a file that does not exist. Once the user answers, G.0's pending test runs `pairs_naming` for round `j`'s path, finds nothing, and resolves round `j + 1` on the `run` arm. The answer never reaches the writer. This is the exact route the core's `### G.0` **Which Phase G answers G.0 consumes.** and `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* guard, and Task 14's drive 3 asserts the opposite.
   **Raised against:** "`gate_round`: `resolve_gate_round(…, TASK_GATE_KEY)`; `index`: `test_fix_plan_path(…, number)`"
   **Must hold:** The park for `unfixable` at `route` names the round and the repo-relative index of the plan G.3 just committed. Neither value may come from a derivation that already counts that index as complete.
   **Class:** Wrong behaviour
   **Failure:** If `run_gates_row` acts on `route`'s `unfixable` stop as Task 12 specifies, then the written park names `<branch>_task_round_<j+1>.md` and round `j+1`. After it is answered, the next drive's `resolve_gate_round` finds no pair naming round `j`'s index, runs round `j+1`'s gates, and dispatches no answer-mode writer.
   **Fix:** In `task_12_plan.md` → **Acting on G.2's stops**, derive the round number and `index` for `unfixable` at `route` from the highest-numbered entry of `records/test_fix_plans.py` → `list_fix_plan_indices(…, TASK_GATE_KEY)` (the index `route_fix_plan` just read), never from `resolve_gate_round`. Pass Task 9 a `GateRound` carrying that number. Add a `tests/test_run_gates_run.py` case: round 1's `write` returns `fixable: 0`, and the park's `Raised by:` line and `Test fix plan:` line both name round 1.

2. **`task_9_plan.md` — a no-clause `error` park quotes a reason that carries the index path**
   Without the `Park answer:` clause, G.2 names the index on no park except `fixable: 0` (`### G.2` → *"It does not name the index — the planner wrote none"*, and the check-failure bullet names the index only *"under the clause"*). Task 9 states the same rule ("No other park names it"). But its `error` park quotes `reason_text` verbatim, and Task 12 passes the node's launch result reason. Task 7's `Failed` reasons for a writer embed the index: `"test-fix-plan-writer returned names <path>, not <index>"` and `"test-fix-plan-writer returned named <index> but wrote no file"`. `records/clarifications.py` → `pairs_naming` matches by byte substring anywhere in the question file. Once round `j`'s index is later committed and its `fixable: 0` park answered, G.0's lookup therefore yields this unrelated `error` pair as well and hands it to the answer-mode writer. That is the plan's own first `Top risks:` failure.
   **Raised against:** "`error`: `escalation_park.md` naming the check that failed, which is `reason_text`, the node's launch result reason, or `not captured`."
   **Must hold:** Without the clause, no G.2 park body contains the index's repo-relative path, whatever text is quoted into it.
   **Class:** Wrong behaviour
   **Failure:** If a no-clause `write` returns a `fix_plan_file` naming another path, then the `error` park body contains `<state_dir>/test_fix_plans/<branch>_task_round_<j>.md`. When that round's `fixable: 0` park is later answered, `gate_answer_pairs` yields both pairs and the writer receives an answer that does not rule on its index.
   **Fix:** In `task_9_plan.md`, have `gate_park` remove the index path from `reason_text` (and from any other quoted value) when `gate_round.arm != "answer"`, for example replacing it with `the test fix plan index`. Extend the "no-clause park" test case so its `reason_text` contains the index path and assert that the body still does not.

3. **`task_6_plan.md` — the new test suite's required header is not called out**
   `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` → *A test file*: "The header `.claude/context/conventions.md` → `## The testing bar` requires". That header is the module docstring opening *"The rule this file exists to enforce"*. Task 6 creates `devscene-flow-host/tests/test_fix_plan_prompts.py`, and its bullet for that file lists cases only, with no header.
   **Raised against:** "**`tests/test_fix_plan_prompts.py`**, records planted under `tmp_path`, every expected prompt a literal written from the core's G.2 text:"
   **Must hold:** Every new test file the task creates is called out with the module docstring header its layer's conventions document requires.
   **Class:** Broken contract
   **Failure:** If the implementer builds `tests/test_fix_plan_prompts.py` from Task 6's bullets, then the new suite lacks the *"The rule this file exists to enforce"* docstring the testing bar mandates, and the unit fails layer review.
   **Fix:** In `task_6_plan.md`, add to the `tests/test_fix_plan_prompts.py` bullet: the module docstring opens *"The rule this file exists to enforce"*, states the rule (G.2's prompts are the core's templates with every token filled from the tree), and names what it deliberately does not cover.

4. **`task_7_plan.md` — the new test suite's required header is not called out**
   Same accompanying-set item as finding 3. Task 7 creates `devscene-flow-host/tests/test_fix_plan_executor.py`, and its bullet lists cases only.
   **Raised against:** "**`tests/test_fix_plan_executor.py`**, over a stub inner executor returning planted `Completed` / `Failed` values"
   **Must hold:** Every new test file the task creates is called out with the module docstring header its layer's conventions document requires.
   **Class:** Broken contract
   **Failure:** If the implementer builds `tests/test_fix_plan_executor.py` from Task 7's bullets, then the new suite lacks the *"The rule this file exists to enforce"* docstring the testing bar mandates, and the unit fails layer review.
   **Fix:** In `task_7_plan.md`, add to the `tests/test_fix_plan_executor.py` bullet: the module docstring opens *"The rule this file exists to enforce"*, states the rule, and names what it deliberately does not cover (routing, parks, prompts).

5. **`task_9_plan.md` — the new test suite's required header is not called out**
   Same accompanying-set item as finding 3. Task 9 creates `devscene-flow-host/tests/test_gate_parks.py`, and its bullet lists cases only.
   **Raised against:** "**`tests/test_gate_parks.py`.** One case per reason × clause state."
   **Must hold:** Every new test file the task creates is called out with the module docstring header its layer's conventions document requires.
   **Class:** Broken contract
   **Failure:** If the implementer builds `tests/test_gate_parks.py` from Task 9's bullets, then the new suite lacks the *"The rule this file exists to enforce"* docstring the testing bar mandates, and the unit fails layer review.
   **Fix:** In `task_9_plan.md`, add to the `tests/test_gate_parks.py` bullet: the module docstring opens *"The rule this file exists to enforce"*, states the rule (each G.2 park carries its origin, and names the index only under the clause or on `unfixable`), and names what it deliberately does not cover.

## Should Fix
- **`task_8_plan.md` — where `route_fix_plan`'s `{j}` comes from is not stated.** Its three narration lines carry `round {j}`, but after G.3's commit `resolve_gate_round` returns `j + 1` for an entry-free index (the same derivation as Must Fix 1). For the `rerun` and `unfixable` lines, state that `{j}` is the number of the highest-numbered index the function read.
- **`task_16_plan.md` — "Replace both occurrences" of *"Phase G's gate round (the round's launch, wait and G tick)"*:** `schemas/devscene.config.schema.json` carries that parenthesised phrase once. Its second `Phase G's gate round` is the bare form the same bullet handles separately. Reword the bullet to say one occurrence plus the bare one.

## Nice to Have
- **`task_12_plan.md`:** `DISPATCH_NEXT_STEP` is not a name in the tree today (`host/run_gates_run.py` has `PAUSE_NEXT_STEP = "call {node}"`, and `host/run_exits.py` has `PAUSE_NEXT_STEP = "dispatch {nodes}"`). Say that the task adds it, and in which module. Also note that a resumed drive starts at `resolve`, not at the named dispatch, so the pause's next-step text describes where the walk halted rather than where it resumes.
