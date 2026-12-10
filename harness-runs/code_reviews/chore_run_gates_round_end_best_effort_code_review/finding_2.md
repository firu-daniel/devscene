### 2. Three run-gates test names still say the halt "ends the round", while each asserts that no round was in flight to end

**File:** `devscene-flow-host/tests/test_run_gates_drive.py` (`test_pause_ends_the_round_and_a_resumed_drive_launches_it_again`, `test_stop_mid_wait_ends_the_round_and_halts`) and `devscene-flow-host/tests/test_run_gates_run.py` (`test_pause_mid_wait_ends_the_round_and_writes_the_g_pause`)

Task 4 reworded these suites' module docstrings and the `# Route 8` / `# Route 9` comments to "tries to end the round", but kept the three function names, which still claim the round ends. Each test injects `_empty_process_table`, and the narration it asserts is `"G: PAUSE during task_round_1: no round in flight to end"` or `"G: STOP during task_round_1: no round in flight to end"`. So the name states an outcome that the test does not show and that the branch no longer promises. No other file in the tree refers to these names (checked with `git grep` outside `harness-runs/`), so renaming them is local.

**Fix:** rename the three functions. Change nothing else in their bodies or in the files.

- `devscene-flow-host/tests/test_run_gates_drive.py`: rename `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` to `test_pause_tries_to_end_the_round_and_a_resumed_drive_launches_it_again`.
- `devscene-flow-host/tests/test_run_gates_drive.py`: rename `test_stop_mid_wait_ends_the_round_and_halts` to `test_stop_mid_wait_tries_to_end_the_round_and_halts`.
- `devscene-flow-host/tests/test_run_gates_run.py`: rename `test_pause_mid_wait_ends_the_round_and_writes_the_g_pause` to `test_pause_mid_wait_tries_to_end_the_round_and_writes_the_g_pause`.

If a new `def` line then goes past `ruff`'s `line-length = 100`, wrap its parameters the way the suite already does.

Verify each edited file on its own, from the repository root:

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py
bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py
```
