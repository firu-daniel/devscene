### 2. No test drives the fix loop's `no_work` park or the delivery of its answer

**File:** `devscene-flow-host/tests/test_run_gates_drive.py` — insert after `test_an_answered_blocker_reaches_round_ones_finding_and_not_round_twos`

A finding whose implementer returns `implemented` without changing a file stops the Run gates walk at the function node `commit`, reason `no_work`, after two refusals. That park takes two routes the `blocker` park does not:

- `host/run_gates_run.py` → `LOOP_STOP_NODES` must include `COMMIT_NODE`, or the stop goes to the planning row's `act_on_exit`, whose text does not name the finding.
- `host/fix_loop.py` → `fix_answers` must pass `function_parks=True`, or the answer is reported as consumed and never reaches the implementer.

The suites cover the parts: `tests/test_fix_loop.py` → `test_an_answer_to_a_function_nodes_escalation_is_kept`, and `tests/test_entry_loop_graph.py` → `test_a_second_no_work_refusal_in_a_row_stops` on the canonical loop graph. `git grep no_work` finds no case in `tests/test_run_gates_drive.py` or `tests/test_run_gates_run.py`, so nothing asserts the composed route through `run_gates_row`. The task prompt asks for a driven test of "A fix that cannot go on parks naming its finding", and only the `blocker` form has one.

The behaviour itself is correct today. A probe over this file's fixtures parked on `Finding 1 of gate round 1`, delivered the answer to the next implementer, consumed pair 1 with the commit, and ticked `G`.

**Fix:** add this case:

```python
# `unit_loop_core.md` row `G.4` over `commit`'s `no_work`: two commits in a row with no work file
# park the finding, and its answer reaches the same finding's next implementer.
def test_a_finding_with_no_work_parks_and_its_answer_reaches_the_next_implementer(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN)
    no_work: dict[str, object] = {"return": {"outcome": "implemented"}}
    command = _agents(
        tmp_path, {"layer-implementer": [no_work, no_work, _implemented("cli/a.txt")]}
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines[-1] == _PARKED
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates commit (script-driven planning)\n" in question
    assert (
        "The G loop escalated at `commit`, reason `no_work`, on Finding 1 of gate round 1.\n"
    ) in question
    assert _argv(record) == []
    _write(worktree / _ANSWER_1, "Write the file.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    prompts = _prompts(tmp_path, "layer-implementer")
    assert len(prompts) == 3
    assert "\nWrite the file.\n" in prompts[2]
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED
```

- [ ] In the same file's module docstring, after "and its answer reaches that finding alone.", add: "A finding whose commit twice finds no work file parks the same way, and its answer reaches its next implementer."
