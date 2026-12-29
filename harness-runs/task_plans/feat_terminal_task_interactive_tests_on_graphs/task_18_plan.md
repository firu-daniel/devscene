### Task 18 — Carry the planted task run through its tests

**Goal:** The task run the end-to-end suites share takes its interactive tests from the graph, and the stand-in for the session makes a failed round's fixes when it is told to. Every suite that runs past the reviews passes again.

**Depends on:** Task 17: `plant_ui_test_plan`, `plant_dev_server`, `tester_answers`. Task 16: after a failed round the call prints `action: done`, `next: E` and `findings: <path>`, and after the last fix the session issues `run` again.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/test_task_planning_run.py`
- `devscene-flow-host/tests/test_terminal_gates_agreement.py`, `test_terminal_reviews_interruptions.py`, `test_terminal_reviews_users_changes.py`, `test_terminal_closing_agreement.py`, `test_terminal_observations_agreement.py` and any other suite there that expects a hand-over at `E` with nothing tested

**Work:**

- [ ] `task_planning_run.py`: `with_ui_tests(titles)` plants a plan and a server; the scripted tester is one of its agents. The commit wrapper's stand-in takes `--unit ui_test_pass` and a merged QA index with `--unit review_plan_file`, both through the real `unit-commit-lib.sh` as its other units are. `kill_at_commit` and `refuse_commits` know both. `_RUN_FLOWS` gains `task_interactive_tests` between `task_skeptic_review` and `task_run_gates`, since the planted ledger's digest covers the new row.
- [ ] `terminal_docs_run.py`: on `next: E` with `findings:` the session's stand-in fixes each open entry of that list with one commit per finding, as row `E.3` has the session do, and issues `run` again. Its `_TESTS_ENTRIES` keeps `R4`, where a round's session still ticks for itself.
- [ ] `tests_open` still plants `E` open. With no plan, the run ticks it. `tests_pass` goes where a suite used it only to stand in for the session's tests.
- [ ] Each suite named above expects the new end: with `E` open and no plan the call goes straight on to the gates. Change the expectation, and add no case.
- [ ] `test_task_planning_run.py`: one run from the reviews through a failed round, its fix, a passed round and the gates.

**Verification:**

- `grep -rn "next: E\|next_entry=\"E\"" devscene-flow-host/tests` shows only cases with a `findings:` path or a stand-in for the row.
- This task changes no user-review suite. The one literal a user-review suite needs, the new flow in `_TASK_WALKS` of `test_terminal_round_starts.py`, is Task 14's.
