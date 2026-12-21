### Task 11 — Hold the round's fix loop to the canonical loop and the documents

**Goal:** Update the static checks for the round's Run gates graph, which now enters a reviewed fix loop. Hold its loop nodes to the canonical reviewed, limited loop, its row to the documents it duplicates, and its hand-off to the one case left, so a drift in any copy is found.

**Depends on:**

- Task 3: `host/fix_loop.py` → `review_gate_fix_row(number, j)` and `REVIEWED_FIX_LOOP_NODES`; `FIX_LOOP_NODES` keeps its five members.
- Task 8: the shipped graph's `pick`, `limit`, `implement`, `review`, `advance`, `commit` and `fix_push`, with `resolve`'s `fix` → `pick`, `pick`'s `done` → `resolve` and `implement`'s `already_passing` → `advance`.
- Task 9: `CHECK_REVIEW_LIMIT` in `host/run_gates.py` → `RUN_GATES_FUNCTIONS`, so check 11 `function-bound` holds the graph's new functions.

**Where this layer stops.** Tests and test-support modules only. A finding these checks raise against shipped code is a fault of the task that owns that code, reported in this task's deviations and not fixed here. None of these files reads a tree of repository files as text, so none takes a `treeGuards` entry.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`
- `devscene-flow-host/tests/test_review_gates_agreement.py`

**Work:**

- [ ] `core_agreement.py`, check 22 `round-hand-off`. `resolve`'s `FIX_OUTCOME` edge routes to `PICK_NODE`, reported at `nodes.resolve.outcomes.fix` for a binding or any other route, and at `nodes.resolve.outcomes` when missing. `gates`'s `IN_SESSION_OUTCOME` edge still routes to a terminal node. Drop the clause that no node of `FIX_LOOP_NODES` is in the graph. Update the check's docstring entry.
- [ ] `entry_loop_graph.py`: `limited=True` needs `review` alone; without `closes_row`, function `check_review_limit` follows `push_branch`. Every other variant's output is unchanged. Update its docstring. `test_entry_loop_graph.py`: a case for `entry_loop_document(review=True, already_passing_closes=True, limited=True)`'s node set, function list and `limit` edges; the existing `ValueError` case for `limited` without `closes_row` becomes the case for `limited` without `review`.
- [ ] `test_core_agreement.py`: check 22's cases.
  - A planted copy of the shipped graph with `resolve`'s `fix` sent to `gates_end` is found at `nodes.resolve.outcomes.fix`.
  - One missing `gates`'s `in_session` edge is still found.
  - The real graphs still give no finding.
- [ ] `test_review_gates_agreement.py`:
  - The header's clause 1 and its cases follow check 22. `test_a_fix_loop_node_in_the_round_graph_is_found` is replaced by a case finding a planted `resolve` → `gates_end`.
  - New: the graph's nodes in `REVIEWED_FIX_LOOP_NODES` equal `entry_loop_document(review=True, already_passing_closes=True, limited=True)`'s nodes, with `push` renamed `fix_push` in node and edge, `loop_end` dropped, and `pick`'s `done` → `resolve`, as `test_run_gates_agreement.py` → `_canonical_fix_loop` does for the task graph. A planted copy with `implement`'s `already_passing` escalating is found.
  - New: `review_gate_fix_row(3, 2)`'s rendered `findings_folder` with `n` `1` is the `<test_fix_findings_root>` cell of `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2, with `<gate_key>` `review_3` and `<gate_round>` `2` substituted, plus `item_1/`. Its `review_first_line` is row `G.4`'s *Review prompt first line* cell in `plugin/instructions/unit_loop_core.md` → `## Substitution table`. The graph's `iteration` cap is the per-unit convergence cap that `### Per-unit review step` states. Each check has a planted-core case with one literal changed, so none passes vacuously.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_agreement.py` passes, and so do `tests/test_core_agreement.py` and `tests/test_entry_loop_graph.py`, run the same way.

**Deviations from plan:**

- Check 10 `prompt-source-in-core` flagged the shipped round graph's `implement` and `review` for having no `promptSource`, so the real graph did not pass. The cause is the checker, which still treated every dispatch node of `user_review_run_gates` as needing a source. The graph is correct: loop prompts come from `host/loop_templates/`. In `core_agreement.py`, `_FIX_LOOP_DISPATCHES` now lists each Run gates flow's fix-loop dispatch nodes. Check 10 skips those nodes, and check 16 `loop-dispatch` holds each to its agent: `implement` → `layer-implementer`, and for the round graph also `review` → `layer-reviewer`. The module docstring entries for checks 10 and 16 are updated. `test_core_agreement.py` adds one case for `review` dispatching another agent.
- A planted copy with `resolve`'s `fix` moved off `pick` does not load: GraphScene's `reachable-from-start` refuses the loop nodes it leaves unreachable. Each such case also routes `gates`'s `interrupted` to `pick`, a route no check reads, as the replaced case did. Both test headers state this.
- `test_entry_loop_graph.py` already had a `limited`-without-`review` case. The `limited`-without-`closes_row` case was dropped rather than turned into a second copy. The remaining case now omits `closes_row`, so it shows `review` alone is the condition.
- `test_review_gates_agreement.py`: its "Deliberately not covered" line said the engine session makes the round's fixes. That is no longer true, so it now points at `tests/test_fix_loop.py` and `tests/test_run_gates.py`.
