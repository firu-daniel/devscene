### 1. Re-plant `test_p2_resolved_makes_a_p2_loop_step_unusable` so the saved walk is a `ui_writer` dispatch again

**Site:** `devscene-flow-host/tests/test_planning_entry.py` → `def test_p2_resolved_makes_a_p2_loop_step_unusable` (near line 599, a navigation hint only), whose body is:

```python
walker = _plant(tmp_path, p1="x", p2="-", story=True)
walker.start(UI_WRITER_ENTRY)
assert _decide(walker, tmp_path) == StartWalk(CONVERGENCE_COMMITS_ENTRY, None, ())
```

**Failing test:** `devscene-flow-host/tests/test_planning_entry.py` — `test_p2_resolved_makes_a_p2_loop_step_unusable` (gate 13j, devscene-flow-host tests).

**Class:** Wrong behaviour

**Failure:** If gate 13j runs `test_p2_resolved_makes_a_p2_loop_step_unusable` against this branch, then it fails with `AssertionError: assert ContinueWalk(outcome=None, pairs=()) == StartWalk(entry='commit_task_plan', resume=None, pairs=(), lost_walk=None)`.

**The failure, quoted from the log** (`harness-runs/test_run_logs/chore_remove_run_mode/task_round_1.log`, gate `test`, leg `13j devscene-flow-host tests`):

```
FAIL  13j devscene-flow-host tests (exit 1, 57 s)
________________ test_p2_resolved_makes_a_p2_loop_step_unusable ________________
    def test_p2_resolved_makes_a_p2_loop_step_unusable(tmp_path: Path) -> None:
        walker = _plant(tmp_path, p1="x", p2="-", story=True)
        walker.start(UI_WRITER_ENTRY)
>       assert _decide(walker, tmp_path) == StartWalk(CONVERGENCE_COMMITS_ENTRY, None, ())
E       AssertionError: assert ContinueWalk(outcome=None, pairs=()) == StartWalk(entry='commit_task_plan', resume=None, pairs=(), lost_walk=None)
tests/test_planning_entry.py:602: AssertionError
======================= 1 failed, 1080 passed in 56.68s ========================
```

**Diagnosis.** This is the first gate round, so there is no earlier log to class this failure against. It is caused by this branch: neither the test file nor `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` changed here, but the graph the test reads did.

- The branch replaced the `ui_writer` skip `run_mode_skips_qa` with `ledger_p2_skipped` in `cli/templates/scripts/flows/task_plan_writing.graph.json` (`"when": "ledger_p2_skipped", "to": "commit_task_plan"`, report `"seeded-skipped"`).
- `HarnessPredicateHost` answers that predicate `True` exactly when the ledger's `P2` mark is `[-]` (`devscene-flow-host/src/devscene_flow_host/host/predicates.py` → `LEDGER_SKIPPED_PREDICATE`, `return mark == SKIPPED_VALUE`).
- Before the branch, the planted ledger's `## Run mode` block said `- skipped: none`. `run_mode_skips_qa` was then `False`, so `walker.start(UI_WRITER_ENTRY)` saved a `ui_writer` dispatch. That is a `P2`-loop step, and `_usable` rejects it because `P2` is resolved (`planning_entry.py` → `_usable`, `if first in _ledger_loop(graph, _P2): if _resolved(marks.p2)`). The decision therefore fell through to `_start_entry`, which gives `commit_task_plan` when `P1` is `x` and `P2` is resolved.
- Now the test plants `p2="-"` *before* starting the walk. The `ui_writer` skip fires on arrival, and the walk saves the `commit_task_plan` function `Call` instead of a dispatch. `decide_planning_entry` continues any saved `Call` with no pairs (`if isinstance(action, Call): return ContinueWalk(None, ())`). That gives `ContinueWalk(None, ())`, and the usability rule this test exists to pin is never reached.

The production behaviour is correct, and the test's premise is out of date. A `[-]` `P2` mark is now a seeded skip that routes `ui_writer` straight to `commit_task_plan`. So a `P2`-loop step can only be saved while `P2` is still open. Only after that can a resolved `P2` make the step unusable. The fix belongs in the test's setup and changes neither its assertion nor the rule it pins.

**Fix.**

- [ ] In `test_p2_resolved_makes_a_p2_loop_step_unusable`, plant the ledger with `P2` open (`_plant(tmp_path, p1="x", story=True)`, so `p2` keeps its `" "` default). The `ledger_p2_skipped` skip then does not fire, and `walker.start(UI_WRITER_ENTRY)` saves the `ui_writer` dispatch.
- [ ] After `walker.start(UI_WRITER_ENTRY)` and before `_decide`, resolve `P2` in the ledger by rewriting it at the same path `_plant` uses, with `p2="-"`. That path is `tmp_path / "state" / "flow_progress" / "feat_x_progress.md"`, written with `_LEDGER_TEMPLATE.format(p1="x", p2="-", p3=" ")` and `encoding="utf-8"`. Lifting that path into a module constant beside `_STORY_INDEX`, or into a small `_write_ledger(root, *, p1, p2, p3)` helper that `_plant` also calls, is acceptable. Either way the planted bytes do not change.
- [ ] Keep the assertion exactly as it is: `StartWalk(CONVERGENCE_COMMITS_ENTRY, None, ())`. Its expected value is a literal taken from `pd_entry`'s order and must not come from the code's new output.
- [ ] Optionally, add one line to the test's docstring, or a comment, saying that `P2` is resolved after the start. Starting with `P2` already `[-]` takes the `ledger_p2_skipped` skip instead.
- [ ] Do not touch `planning_entry.py`, `predicates.py` or the graph: the failure is in the test's setup, not in the code under test.
