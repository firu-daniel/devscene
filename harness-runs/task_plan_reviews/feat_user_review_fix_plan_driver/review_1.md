# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — the graph, as its node table states it, is refused by GraphScene's static check, so nothing can load it**
   `fix_plan_round` declares `writer`, so it is a review loop and check 9 (`graphscene/src/graphscene/engine/static_check.py` → `_round_fan_out`, `_stray_edges`) runs its review-loop rules on it. Those rules require the writer to route at least one outcome directly to the round, and admit an edge into the round only from its gates and its writer. The table routes the writer's `returned` to `commit_lessons`, and reaches the round from `push_draft`. `load_graph` therefore raises a stage `static` `GraphError` with two violations:
   - `nodes.fix_plan_round.writer`: `round-fan-out: writer 'fix_plan_writer' of round 'fix_plan_round' routes no outcome to the round`
   - `nodes.push_draft.outcomes.pushed`: `round-fan-out: round 'fix_plan_round' is targeted by 'push_draft' outcome 'pushed', which is neither a verdict edge of one of its gates nor an edge of its writer`

   `graphscene/tests/engine/test_static_check.py` pins both rules (`test_round_fan_out_iv_a_writer_routing_nothing_to_the_round_is_named`, `test_round_fan_out_v_a_route_from_another_node_is_named`). `task_plan_writing.graph.json`, which the task says to follow, passes because `plan_writer`'s `returned` goes straight to `plan_round`. Task 2's verification runs only the JSON Schema, which does not see this, and no task changes GraphScene. `commands/run_driver.py` → `_graph` loads every graph of the engine through `load_graph_file`, so the first failures appear in Tasks 5 and 9, whose targets do not include the graph or GraphScene. This finding comes from reading the check's code; the graph does not exist yet to run it on.
   **Raised against:** "| `push_draft` | `push_branch` | `pushed` → `fix_plan_round` |"
   **Must hold:** The graph Task 2 ships loads through `graphscene.load_graph_file` with no violation, still commits and pushes the lessons and the draft before any review, and Task 2's own verification proves that it loads.
   **Class:** Wrong build
   **Failure:** If the implementer writes the graph from Task 2's table, then `load_graph_file` raises a `static` `GraphError` with the two `round-fan-out` violations above, and Tasks 5, 8, 9 and 10 cannot load the graph they depend on.
   **Fix:** Choose one route and state it in the plan.
   - Widen check 9: add a `graphscene`-layer task, ordered before Task 2 and named in its **Depends on**, that lets a review loop's writer reach the round through a chain of function nodes, and admits the edge of the last node of such a chain. Its targets are `graphscene/src/graphscene/engine/static_check.py` with its docstring, `graphscene/tests/engine/test_static_check.py` with a clean case and a planted case for each clause, and `graphscene/README.md` where it states the rule. Add the readiness entry and extend the story index's **Ship order** paragraph. Gate 3's paragraph in `docs/development.md` describes these checks; have Task 17 update it if the new rule makes it wrong.
   - Or redraw the nodes in `task_2_plan.md` so that the writer's `returned` goes to the round, and state in Tasks 4 and 8 what commits the lessons and the draft before the gates go out.

   Either way, add to Task 2's **Verification** that `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/user_review_fix_planning.graph.json` prints `{"stage": null, "violations": []}`.

2. **`task_10_plan.md` — the new table row breaks three cases of `test_core_agreement.py`, which the task does not target**
   `phase_table_violations` takes `host/phases.py` → `PHASE_TABLES` as its default table. Three existing cases in `devscene-flow-host/tests/test_core_agreement.py` run it over a hand-written set of graphs and assert the whole list of violations:
   - `test_a_row_with_no_graph_is_found`
   - `test_a_setup_row_whose_flow_has_no_core_is_found`
   - `test_a_setup_graph_routing_a_ledger_is_found`

   Once Task 10 adds `FIX_PLANNING_PHASE` to the `user_review` table, each one also gets `tables.user_review[0]` with `phase-table: flow 'user_review_fix_planning' has no graph to check`, and fails. Task 9 cannot absorb this: the row does not exist yet there, and Task 9 says "Every existing case passes with no change to what it expects." The cases that use `_real_graphs()` fail too unless that helper has gained the new graph by then, which Task 9 does not state.
   **Raised against:** "`devscene-flow-host/tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_graph_change.py`, `tests/test_setup_functions.py`, `tests/test_setup_run.py`, `tests/test_run_driver_command.py`, `tests/test_user_review_setup_drive.py`"
   **Must hold:** The task that adds the row to `PHASE_TABLES` also updates every existing test whose expected value that row changes, and names that test file in its targets and its verification.
   **Class:** Wrong build
   **Failure:** If the implementer adds the `user_review` row as Task 10 states and edits only the test files it names, then the three cases above fail on an extra `tables.user_review[0]` violation, and no later task repairs them.
   **Fix:** In `task_10_plan.md`, add `tests/test_core_agreement.py` to `### Targets`, and say in the tests bullet that `test_a_row_with_no_graph_is_found` gains the new violation and the other two cases gain the new graph in their mappings. In `task_9_plan.md`, say that `_real_graphs()` gains the new graph.

3. **`task_5_plan.md` — `interrupted_paths` returns `()` for a "finished" walk, and in GraphScene a walk that stopped on `<escalate>` is finished**
   `graphscene/src/graphscene/engine/transitions.py` → `take_binding` settles a `Stop` as `awaiting` `done`, the state `engine/walker.py` answers with "the walk has finished". So the literal rule gives `()` after a park for the limit, a `blocker` or an `error`. The reason it states, "there everything was committed", is false when the writer itself fails. A writer whose attempts run out during a revision leaves the committed plan index and finding files modified. Task 6 returns them to `HEAD` only before a writer run, and Task 7 commits on this stop only "when a gate was out". `check_tree` then finds those tracked files modified on the next launch.

   Counting every `Stop` as unfinished is not safe either. At the limit the plan is committed and the question names it, so a person may edit it before answering. The paths would then be left out of the check, and Task 6's return to `HEAD` would delete that edit with no notice.
   **Raised against:** "It returns `()` only for a readable walk that is finished or waits on `<questions_ask>`: there everything was committed, so a change is a person's."
   **Must hold:** Task 5 states the result for a walk saved at a `Stop`, by reason. After a writer's failure the answered round goes on without a working-tree park over the driver's own leftovers, and a person's edit made while the round waits at the limit is never removed without notice.
   **Class:** Wrong build
   **Failure:** If the implementer reads "finished" as GraphScene does and a writer's attempts run out during a revision, then the launch after the answer parks at `check_tree` on the plan files the failed writer left modified, and the answer does not reach the writer.
   **Fix:** In `task_5_plan.md`, replace "finished" with the saved steps it means: `()` for an `End`, for a wait on `<questions_ask>` and for a `Stop` with reason `cap`; every path for a `Stop` with reason `error` or `blocker`. Add a verification case for each. In `task_10_plan.md`, extend the verification bullet on a modified plan file with both kinds of stop. Alternatively, have Task 7 return the writer's paths to `HEAD` before it parks on a writer's failure, and keep `()` for every `Stop`.

## Should Fix
1. **`task_7_plan.md` — no action is stated for the `branch_gone` stop.** This repeats round 0's item, which is still open. Task 2 routes every push node's `branch_gone` to `<escalate>`, but Task 7's parks cover only the reasons `cap`, `blocker` and `error`, a failed call and a refused step. State the park and its raiser. The raiser must be the push node, as `host/run_exits.py` does for a `Stop` at a function node, so that its answer never counts as one for the writer. Add a case.
2. **`feat_user_review_fix_plan_driver_story_plan.md` → `## Scope register` — derivation entry D misses adopter-facing READMEs about the fix-plan loop's limit, and no entry reaches this repository's copies of the READMEs Task 16 edits.**
   - `cli/templates/state-dir/architecture_user_review_reviews/README.md` and `cli/templates/state-dir/business_parity_user_review_reviews/README.md` say the cap counts rounds "since a resumed session's start". That becomes false for a round the driver plans.
   - `harness-runs/flow_progress/README.md` and `harness-runs/plan_revisions/README.md` are identical to their templates today, and will differ once Task 16 lands. The previous driver change re-rendered them in a commit of its own. The same holds for `harness-runs/architecture_user_review_reviews/README.md` if its template changes.

   Replace entry D with the wider `git grep -nE "fix_plan_<N>_revision|plan_revisions|user_review_<N>|resumed session's start" -- plugin docs cli/templates "harness-runs/*/README.md" ":!docs/*research*" ":!*.sh" ":!*.json"`, and add `"harness-runs/flow_progress/README.md"` to entry B's paths together with the phrase `at fix planning`, which entry B already matches. Give the two templates `change` rows under Task 16 and the `harness-runs/` copies `change` rows under Task 17. `plugin/instructions/user_review_fixes_instructions_autonomous.md`, which the wider entry also reaches, needs a `no-change` row.
