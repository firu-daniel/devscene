### Task 2 — Read one round's test-fix answers by its round line

**Goal:** Let `FixItemAnswers` serve the test fixes of one user-review round as well as the round's fixes: keep only the answered questions of this round and of the fix loop's nodes, and tell which of them name a test fix, so an answer reaches that fix's next attempt and a review-limit answer starts its count again.

**Where this layer stops.** This task widens the constructor; every new parameter defaults to today's value, so the fixes row (`host/loop_run.py`, `LoopRequest.fix_items`) behaves exactly as before. Writing a park with the round's line is Tasks 4 and 5. Building the instance for a round is Task 9, which passes the arguments below. The predicate naming a round's test fix is Task 3's `names_review_gate_fix(number)`; this task takes any predicate.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_answers.py`
- `devscene-flow-host/tests/test_fix_item_answers.py`

**Work:**

- [ ] Constructor: `FixItemAnswers(graph, row, *, repo_root, state_dir, branch, names: Callable[[str], bool] = names_fix, round_line: str | None = None, nodes: Collection[str] | None = None)`.
  - `names` replaces the direct `names_fix` call in `_question`: a question's `fix` is its `escalation_unit` when `names(unit)` holds, else `None`.
  - With `round_line` given, the pairs are `records/round_parks.py` → `read_round_pairs(repo_root, state_dir, branch, graph.flow, round_line)`, and a pair is archived when its index is not among `read_answered_pairs`' indices. Without it, the pairs are read as today.
  - With `nodes` given, a pair is kept only when `call_failures.origin_node(graph, pair.raised_by)` is in `nodes`, on top of `_raised_by_graph`.
- [ ] `notes_for`, `unit_committed`, `answered_after` and `consumed` keep their rules over the kept pairs. Update the docstring's rule for the three parameters and say the defaults are the fixes row's.
- [ ] `test_fix_item_answers.py`: new cases with planted question and answer files under `tmp_path`.
  - A round line keeps a pair whose question carries `Run gates: user-review round 2` and drops an otherwise identical one carrying `Run gates: user-review round 1`. An archived pair carrying the line is kept and is not in `consumed`.
  - `nodes={"implement", "limit"}` drops a pair raised at `gates`.
  - A `names` predicate accepting only `Finding 1 of gate round 1 of user-review round 2` gives that unit's answer to `notes_for` of that label, and to no `Finding 1 of gate round 1 of user-review round 1` label.
  - `answered_after` reads a review-limit line from a question naming the accepted unit.
  - The existing cases stay unchanged and pass.
  - **Deviations from plan:** The `nodes` case drops a pair raised at `commit` instead of at `gates`. The suite's graph is `user_review_fixes.graph.json`, which has no `gates` node, and the run-gates graph gets `implement` and `limit` only in Task 8. A pair at a node the graph lacks is already dropped by `_raised_by_graph`, so a `gates` pair would not show that `nodes` filters anything. `commit` is a function node `UnitAnswers` keeps with `function_parks=True`, so dropping it shows the `nodes` filter at work.
    - **Assumption:** Without `round_line`, the pairs are read exactly as before, with top-level and archived pairs each filtered by `_raised_by_graph` before they are merged. With `round_line`, the top-level indices that decide `archived` are every top-level answered pair, unfiltered, as the plan states. This is reversible: it is one branch of the constructor.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_answers.py` passes.
- `grep -n "FixItemAnswers(" devscene-flow-host/src/devscene_flow_host/host/loop_run.py` shows the fixes row's call unchanged, with no new argument.
