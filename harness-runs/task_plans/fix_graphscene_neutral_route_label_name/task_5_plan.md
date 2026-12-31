### Task 5 — Move the flow host's tests to the milestone names and pin the resume

**Goal:** The flow host's suite and its graph checker use GraphScene's new names, and two cases pin what this rename must not break: a planning run interrupted right after its plan review passed resumes at the same step, and a graph with the old key is refused.

**Depends on:** Task 3 (the shipped graphs are format 7, with `P1` and `P2` under `milestone`) and Task 4 (the host reads `RouteEdge.milestone` and `MilestonePassage(name)`, and still prints `ledger: <id>`).

**The rule for this task.** Change the names the tests use to build GraphScene values and graphs, never the output they expect. Every expected `ledger: P…` line and every `["ledger", …]` record stays as it is: that they still hold is the evidence that `flow-walker.sh` prints the same output.

### Targets

All under `devscene-flow-host/tests/`:

- `core_agreement.py`, `test_core_agreement.py`
- `entry_loop_graph.py`, `test_calls.py`, `test_single_row.py`, `test_terminal_drive.py`
- `test_planning_entry.py`
- `test_fix_plan_functions.py`, `test_planning_functions.py`, `test_printed_reads.py`, `test_render.py`, `test_round_gates.py`, `test_walking.py`
- `test_flow_walker.py`, `test_re_entry.py` (docstrings only)

**Work:**

- [ ] `core_agreement.py`: read `edge.milestone` in `_ledger_violations` and `_row_route_violations`, and report check 5's violation at `nodes.<node>.outcomes.<outcome>.milestone`, the field's path in the graph. The check id `ledger-id-known` and the reason texts stay, because they speak of DevScene's ledger ids. In the module docstring, checks 5 and 15 name the edge's `milestone`. In `test_core_agreement.py`, move every planted, removed or inspected edge key `ledger` to `milestone`, and the expected path with it. The test that finds no tick in the interactive-test-fixes graph must look for `milestone`, or it would pass without checking anything.
- [ ] Planted graphs: `formatVersion` 7 in `entry_loop_graph.py`, `test_calls.py`, `test_single_row.py` and `test_terminal_drive.py`. `test_calls.py` → `_edge` plants `milestone`, with its parameter renamed. "format-6" becomes "format-7" in the docstrings of the target files that state it.
- [ ] Replace `LedgerPassage` with `MilestonePassage` in every target file that builds one, positional argument unchanged.
- [ ] `test_planning_entry.py`: rename the passage in `test_a_saved_call_carrying_the_p1_passage_is_continued` and strengthen it to cover a real interruption. After the walk stops at `commit_round_pass`, open a second walker over the same root with `open_walker`, and assert that its current step is the same `Call`, still carrying `MilestonePassage("P1")`, and that the decision is `ContinueWalk(None, ())`. The existing case that pins `_ledger_loop` for `P1` and `P2` on the real planning graph keeps its expected sets unchanged.
- [ ] `test_walking.py`: add a case that the shipped planning graph with `plan_round`'s `PASS` label moved back to the key `ledger` is refused by `load_graph` with a `GraphError` at stage `schema`, naming `nodes.plan_round.outcomes.PASS`. Build it in memory from the real file.

**Verification:**

- Every edited test file passes, `entry_loop_graph.py` and `core_agreement.py` through the edited suites that import them.
- `git grep -nE 'LedgerPassage|\["ledger"\]|"formatVersion": 6' -- devscene-flow-host` prints no line outside these two places: the malformed printed-reads record in `test_printed_reads.py` → `_MALFORMED` (`"carried": [["ledger", "P1"], ["ledger"]]`), which is DevScene's own record format and stays unchanged, and the new refusal case in `test_walking.py`, if the way it plants the old key matches.
- `git diff -- devscene-flow-host/tests` removes no line containing `ledger: P`.
