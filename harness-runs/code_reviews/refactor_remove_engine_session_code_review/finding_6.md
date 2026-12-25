### 6. The flow host and the watcher document attribute parks to a terminal session, which writes none

**File:** `devscene-flow-host/README.md` (**A user-review round's Run gates.**, the **The answers.** bullet) — "one raised by the session of a flow typed in a terminal"; `docs/watcher.md` (the round sequence, step 5) — "one the session of a flow started from a terminal raised"; and the tests listed below

The branch renamed "an engine session's park" to a terminal session's. A session typed in a terminal raises no park of its own: `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)` now says it "writes none but the screen's", and both autonomous implementation forks say "Write no file." The flow host's modules already state it correctly: `records/round_parks.py`, `records/fix_plan_parks.py` and `host/fix_item_answers.py` speak of the screen's park or of "a pair of any other origin". The README, the watcher document and the tests contradict them. What the tests plant is a question file whose origin names no flow. Confirmed by reading.

**Fix:** change names and prose only, no assertion and no planted value.

- `devscene-flow-host/README.md`: replace "so another round's park, one raised by the session of a flow typed in a terminal and the task run's never hold it" with "so another round's park, the prompt-injection screen's and the task run's never hold it".
- `docs/watcher.md`: replace "another round's park, one the session of a flow started from a terminal raised, and the task run's never hold the row" with "another round's park, the prompt-injection screen's and the task run's never hold the row".
- `devscene-flow-host/tests/test_engine_run.py`: rename `test_a_parked_round_holds_the_fix_plans_unused_answers_and_a_terminal_sessions` to `test_a_parked_round_holds_the_fix_plans_unused_answers_and_a_pair_of_no_flow`.
- `devscene-flow-host/tests/test_fix_item_answers.py`: in the module docstring, replace "and reads nothing another graph or a terminal session raised" with "and takes no pair of any other origin"; rename `test_a_pair_another_graph_or_a_terminal_session_raised_is_never_taken` to `test_a_pair_of_any_other_origin_is_never_taken`.
- `devscene-flow-host/tests/test_review_gates_run.py`: in the module docstring, replace "leaves a terminal session's pair and a task-run pair" with "leaves a pair whose origin names no flow and a task-run pair".
- `devscene-flow-host/tests/test_run_gates_run.py`: rename `test_a_terminal_session_phase_g_pair_is_never_consumed` to `test_a_phase_g_pair_of_no_flow_is_never_consumed`.
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`: in the module docstring, replace "a terminal session's answered pair" with "an answered pair whose origin names no flow"; rename `test_a_terminal_sessions_answered_phase_g_pair_stays_and_is_held_on_a_park` to `test_an_answered_phase_g_pair_of_no_flow_stays_and_is_held_on_a_park`.
- `devscene-flow-host/tests/test_user_review_ui_test_plan_drive.py`: in the module docstring, replace "A pair another round, the fixes or a terminal session raised is in no writer's prompt" with "A pair of another round, of the fixes or of no flow is in no writer's prompt".

Re-wrap each edited docstring to the package's 100-column limit. Leave every other "terminal session" in the suites: a list, a digest block, a summary section or a tick is something such a session does write.
