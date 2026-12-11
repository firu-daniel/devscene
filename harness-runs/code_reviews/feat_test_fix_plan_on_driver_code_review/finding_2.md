### 2. The Run gates row's function-failure parks quote the test fix plan index, so answer mode binds their pairs to it

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` (`_park`) — "park = function_failure_park(node, result)"; and `devscene-flow-host/src/devscene_flow_host/host/run_gates.py` (`NOT_COMMITTED_ERROR`) — "\"{function} at '{node}': {index} is not committed\""
**Class:** Wrong behaviour
**Failure:** If `route_fix_plan` returns `NOT_COMMITTED_ERROR`, the user answers its `task_run_gates route` park, and the same round's `fixable: 0` park is answered later, then `FixPlanPromptBuilder` sends `test-fix-plan-writer` a `Park answer:` clause that also carries the route-failure pair.

`records/clarifications.py` → `pairs_naming` binds an answered pair to an index whenever the question file's bytes contain the index's repo-relative path. It searches the top level and `answered/` alike. `host/gate_rounds.py` → `gate_answer_pairs` passes every such pair to the answer-mode writer. `host/gate_parks.py` therefore names the index only under the clause and on `unfixable`, and replaces it with `INDEX_STAND_IN` everywhere else. The function-failure parks that `run_gates_run._park` writes for this row's own function nodes get no such treatment. `call_failures.FAILURE_BODY` quotes the call's `reason` verbatim. `route_fix_plan`'s `NOT_COMMITTED_ERROR` always spells `index.rel`. A `RecordError` from `read_index_text`, or a `commit-on-branch.sh` error line at `commit_plan`, can carry the path as well. Such a park's pair has a function origin, so the watcher archives it into `answered/`, where `pairs_naming` still finds it. This is the risk the story index's `Top risks:` names, *"A G.2 park naming the index without the clause would hand an unrelated answer to a later answer mode"*. It also breaks G.0's rule that *"Every other Phase G park leaves no index pending, so its answer is read by no agent"* (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round`, **Which Phase G answers G.0 consumes.**).

Confirmed by a probe run through `bash scripts/python-service.sh --package devscene-flow-host probe <scratch file>`. The probe built `function_failure_park` for the `route` node over `Failed("agent", NOT_COMMITTED_ERROR…)`, which printed `body names index: True`. It then planted that park as `answered/question_1.md` with an `answer_1.md` beside it, and `pairs_naming(root, "state", "b", "state/test_fix_plans/b_task_round_1.md")` printed `('state/clarifications/b/answered/question_1.md',)`. The later answer-mode prompt was established by reading `gate_answer_pairs` and `FixPlanPromptBuilder._build`, and was not executed.

**Fix:** scrub every listed test fix plan index out of a function-failure park's quoted reason before it is written, and stop `NOT_COMMITTED_ERROR` from spelling the path. The fix edits four files: `host/run_gates.py`, `host/run_gates_run.py`, `tests/test_run_gates.py` and `tests/test_run_gates_run.py`.

1. In `host/run_gates.py`, change `NOT_COMMITTED_ERROR` to `"{function} at '{node}': round {j}'s test fix plan index is not committed"`. In `_route`, format it with `j=index.number` in place of `index=index.rel`. Update the module docstring's `route_fix_plan` bullet to the same wording.
2. In `host/run_gates_run.py` → `_park`, read `list_fix_plan_indices(request.worktree, state_dir, branch, TASK_GATE_KEY)` through `asyncio.to_thread`. Pass `function_failure_park` a scrubbed result:

```python
def _scrubbed(result: NodeResult | None, paths: tuple[str, ...]) -> NodeResult | None:
    def scrub(text: str) -> str:
        for path in paths:
            text = text.replace(path, INDEX_STAND_IN)
        return text

    if isinstance(result, Failed):
        return replace(result, reason=scrub(result.reason))
    if isinstance(result, Completed) and result.detail:
        return replace(result, detail=scrub(result.detail))
    return result
```

   Call it as `function_failure_park(node, _scrubbed(result, tuple(index.rel for index in indices)))`. Import `INDEX_STAND_IN` from `host/gate_parks.py`, `Completed` and `Failed` from `graphscene`, and use the `dataclasses.replace` that is already imported. Add one clause to the module docstring's `<ask>` bullet: *"its quoted reason with every listed test fix plan index replaced by `gate_parks.INDEX_STAND_IN`"*.
3. In `devscene-flow-host/tests/test_run_gates.py`, step 1's new wording breaks two existing assertions, so update them. In `test_route_with_an_uncommitted_index_fails` and in `test_route_with_a_modified_index_fails`, replace

```python
    assert result == Failed("agent", f"route_fix_plan at 'route': {_INDEX_1} is not committed")
```

   with

```python
    assert result == Failed(
        "agent", "route_fix_plan at 'route': round 1's test fix plan index is not committed"
    )
```

   Write the new literal out in full rather than formatting it from `NOT_COMMITTED_ERROR`. `_INDEX_1` is round 1's index, `harness-runs/test_fix_plans/feat_x_task_round_1.md`, so `j` is `1`. Leave the other assertions in both cases as they are.
4. Add one case to `devscene-flow-host/tests/test_run_gates_run.py`. Plant a round whose index is untracked when `route` runs, so `route_fix_plan` fails with `NOT_COMMITTED_ERROR`. Drive the row. Then assert that the written question file does not contain `state/test_fix_plans/b_task_round_1.md`, and that `pairs_naming` over it yields `()`. Adapt the index path to the test file's own state directory and branch constants.
5. Run the two test files this fix edits, and only those: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates.py`. The full suite runs later, in the Run gates phase.

**Deviations from plan:**
- Step 4: the case `test_a_route_failure_park_never_names_the_index` makes the index untracked when `route` runs by replacing the `push-branch.sh` stub with one that runs `git rm --cached` on `_INDEX_1`. The index is still written and committed by the real `fixable: 0` → `commit_plan` → `plan_push` path. Before asserting that `pairs_naming(worktree, "harness-runs", "feat_x", _INDEX_1) == ()`, the case plants `answer_1.md`, because `pairs_naming` returns only answered pairs. Without that answer the assertion would pass even with the bug present.
- **Assumption:** no mutation run proved that the new case fails without the fix. It is reversible: reverting step 1 and step 2 together and rerunning `tests/test_run_gates_run.py` would show it.
