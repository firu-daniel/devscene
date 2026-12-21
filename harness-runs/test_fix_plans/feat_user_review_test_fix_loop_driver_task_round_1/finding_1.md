### 1. Walk the hand-off test to `gates_end` through `in_session`, not the rerouted `fix` arm

**Site:** `devscene-flow-host/tests/test_review_gates_exits.py` → `test_an_end_with_rg_open_hands_off_at_rg`, the line `assert run.act(run.walk("fix")) == ("handed_off", "RG")` (around line 471, as a navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_review_gates_exits.py` — `test_an_end_with_rg_open_hands_off_at_rg` (gate `13j devscene-flow-host tests`)

**Class:** Wrong behaviour

**Failure:** If the running program runs `test_an_end_with_rg_open_hands_off_at_rg`, then `_Run.act` gets `run.walk("fix")` and fails with `AssertionError: Call(node='pick', function='pick_entry', args=mappingproxy({}), counters=mappingproxy({'layer': 0, 'iteration': 0, 'redo': 0}), closed_round=(), passed=())`, because that walk now stops at the `pick` call and never reaches an `End`.

**Failure quoted from the log:**

```
    def test_an_end_with_rg_open_hands_off_at_rg(tmp_path: Path) -> None:
        run = _Run(tmp_path)
        _ledger(run, " ")
    
>       assert run.act(run.walk("fix")) == ("handed_off", "RG")
               ^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_review_gates_exits.py:471: 
...
    def act(
        self, exit_: RunExit | Step, *, failed_review: FailedReview | None = None
    ) -> tuple[StopKind, str | None]:
>       assert isinstance(exit_, (End, Halt, Interrupt, Stop)), exit_
E       AssertionError: Call(node='pick', function='pick_entry', args=mappingproxy({}), counters=mappingproxy({'layer': 0, 'iteration': 0, 'redo': 0}), closed_round=(), passed=())
E       assert False

tests/test_review_gates_exits.py:131: AssertionError
================= 1 failed, 4492 passed in 1808.27s (0:30:08) ==================
```

**Diagnosis:** *New this round.* This is round 1, and no earlier log exists.

- Commit `66ca7043` (Task 8) changed `resolve`'s `fix` outcome in `cli/templates/scripts/flows/user_review_run_gates.graph.json`. It used to be `{"to": "gates_end"}` and is now `{"to": "pick"}`. The graph's description now says "The walk ends at gates_end only on a launcher answer of in-session".
- `devscene-flow-host/tests/test_core_agreement.py` says the round requires "`resolve`'s `fix` to route to `pick` and `gates`' `in_session` to the terminal node". So the graph is correct, and the test has not caught up with it.
- The code under test is also correct. In `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` → `act_on_review_gates_exit`, the `isinstance(exit_, End)` branch reads the `RG` mark, narrates `HAND_OFF_LINE` and returns `("handed_off", entry)`. It does not depend on which arm reached the `End`.
- In the current graph, an open `RG` can still reach `gates_end` by one route: `resolve` `run` → `gates`, then `gates` `in_session` → `gates_end`.

**Fix:**

- [ ] In `test_an_end_with_rg_open_hands_off_at_rg`, change `run.walk("fix")` to `run.walk("run", "in_session")`. Keep the expected value `("handed_off", "RG")` and the two assertions after it (`run.narrated == ["G: the engine session runs this round's Run gates from here"]` and `run.questions() == []`) exactly as they are.
- [ ] Bring the `End` clause of the module docstring in `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` up to date. It currently says an open mark is one "which only the `fix` arm and the launcher's `in-session` answer reach". Change it to say that only the launcher's `in-session` answer reaches it, since the `fix` arm now enters the fix loop at `pick`.
- [ ] The test file's own header, line 8 (*"an `End` hands off with `RG` only while `RG` is open"*), is still true. Leave it unchanged.

**Deviations from plan:** The row-`G.4` before-run and after-run of `tests/test_review_gates_exits.py` through `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_exits.py` were refused (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`). So the fix-site fallback applied. Reading the fix site showed it still held `run.walk("fix")`, so the fix had not landed, and I implemented it. That the new walk reaches `gates_end` rests on reading `cli/templates/scripts/flows/user_review_run_gates.graph.json`: `resolve` → `run` `{"to": "gates"}`, then `gates` → `in_session` `{"to": "gates_end"}`. It was not checked by running the test. The Run gates phase's gate `13j` checks it. The whole-tree `bash scripts/typecheck.sh` ran and ended `PASS: typecheck`.
