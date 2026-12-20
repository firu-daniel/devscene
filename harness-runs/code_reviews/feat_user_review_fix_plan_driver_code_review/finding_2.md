### 2. Refuse a function node's skip into a review loop's round

**File:** `graphscene/src/graphscene/engine/static_check.py` (`_stray_edges`) — "if isinstance(node, DispatchNode) and node_id not in r.gates:"

Check 9 refuses every way into a review loop's round except a gate's verdict edge and a route edge of the writer or its chain. `_stray_edges` tests skips only on a `DispatchNode`, but a `FunctionNode` carries `skip` too (`graphscene/src/graphscene/model/flow_graph.py` → `FunctionNode`), and `_walked` follows it. So a function node's skip into the round passes the check, whether or not the node is in the writer's chain.

A probe loaded `user_review_fix_planning.graph.json` with one skip added, `{"when": "phase_parity_off", "to": "fix_plan_round"}`:

| Node given the skip | `load_graph` |
|---|---|
| `commit_lessons`, a function node in the writer's chain | loads |
| `commit_round_fail`, a function node outside it | loads |
| `fix_plan_writer`, a dispatch node | refused, `round-fan-out` |

With the first one the walk would open the review round without committing the draft. The gap is older than this branch, but this branch puts function nodes between the writer and the round, which is where it now matters. It is a Should Fix because no shipped graph has such a skip.

**Fix:**

1. In `_stray_edges`, replace the condition before the skip loop. A writer that is not a dispatch node stays check 8's alone, as `_admitted` already has it:

   ```python
        check_8s_alone = node_id == loop.writer and not isinstance(node, DispatchNode)
        if (
            isinstance(node, DispatchNode | FunctionNode)
            and node_id not in r.gates
            and not check_8s_alone
        ):
   ```

   The loop body and its violation text stay as they are.

2. In the module docstring, change "a resume at the round is refused, from a chain node too." to:

   ```
   a resume at the round is refused, from a chain node too, and so is a skip to the round from any
   dispatch or function node that is not one of its gates.
   ```

   Re-wrap the paragraph to the 100-column limit.

3. In `graphscene/tests/engine/test_static_check.py`, add two cases beside `test_round_fan_out_v_a_chain_node_resuming_at_the_round_is_named`. `_function` already takes `skip` as a keyword:

   ```python
   _STRAY_SKIP = Violation(
       "nodes.f.skip[0]",
       "round-fan-out: round 'r' is targeted by a skip of 'f', which is not one of its gates",
   )


   def test_round_fan_out_v_a_chain_node_skipping_to_the_round_is_named() -> None:
       nodes = _base()
       nodes["a"] = _dispatch({"done": {"to": "f"}})
       nodes["f"] = _function({"done": {"to": "r"}}, skip=[{"when": "off", "to": "r"}])
       assert _check(nodes) == [_STRAY_SKIP]


   def test_round_fan_out_v_a_function_node_outside_the_chain_skipping_to_the_round_is_named() -> None:
       nodes = _base()
       nodes["a"] = _dispatch({"done": {"to": "r"}, "crashed": {"to": "h"}})
       nodes["h"] = _dispatch({"done": {"to": "f"}})
       nodes["f"] = _function({"done": {"to": "t"}}, skip=[{"when": "off", "to": "r"}])
       assert _check(nodes) == [_STRAY_SKIP]
   ```

   Shorten the second name if it passes the 100-column limit. In the file's header, name a function node's skip into the round among the planted cases.

The two new cases were written by reading the suite's helpers and were not run.

**Deviations from plan:**

- Added a third case, `test_round_fan_out_v_a_non_dispatch_writer_skipping_to_the_round_is_check_8s_alone`: it plants the `check_8s_alone` clause the fix adds, which neither of the two cases reaches.

**Verify:** `bash scripts/python-service.sh --package graphscene test tests/engine/test_static_check.py`
