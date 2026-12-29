### Task 12 — Carry the planted round through its tests

**Goal:** The user-review round the end-to-end suites share takes its interactive tests from the graph, and the stand-in for the session has a failed test round's findings fixed when a call names their list.

**Depends on:** Task 10: after a failed test round a call prints `action: done`, `next: R4` and `findings: <absolute path>`, and after the last fix the session issues `run` again.

**Where this task stops.** Tasks 13 and 14 bring the other suites in line. They fail until then.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/test_round_planning_run.py`

**Work:**

- [ ] `round_planning_run.py`: `with_ui_tests(titles)` plants a UI-test plan and a dev server from `fake_interactive_tests.py`, and `qa-tester` is scripted as the other agents are. The commit wrapper's stand-in takes `--unit ui_test_pass`, and `--unit review_plan_file` and `--unit review_item` for a merged QA list, with the real `unit-commit-lib.sh`, as `task_planning_run.py`'s does. `kill_at_commit` and `refuse_commit_of` can name a pass, a test round's list and the tick of `R4`.
- [ ] `terminal_docs_run.py`: `read_action` reads `findings:`. On `next: R4` the session's stand-in has each open entry of that list fixed: it writes the next of `fixes`, saves a layer review under `qa_review_point_reviews/<name of the list's folder>/item_<N>/`, commits both with the finding's tick in one commit, as row `E.3` has a session of a user-review round do, and types `run` again. With no `fixes` left the drive ends there. The `tests` argument goes: no session ticks `R4` any more.
- [ ] `tests_pass` goes from the planted round, and with it every statement of its docstring that a typed drive ends by itself at `R4`. `stops_before_gates` stops a typed drive after the tick of `R4`, through the `STOP` file as after any other entry. A round planted with `phases.qa` on and no `with_ui_tests` has no UI-test plan, so the run ticks `R4` at once.
- [ ] `test_round_planning_run.py`: its cases follow, and one new run goes from the update through a failed test round, its fix and a passed one to the gates.

**Verification:**

- No case starts a server that is alive when it ends.
- `grep -n "tests_pass" devscene-flow-host/tests/round_planning_run.py devscene-flow-host/tests/terminal_docs_run.py devscene-flow-host/tests/test_round_planning_run.py` has no hit.

**Deviations from plan:**

- `bash scripts/typecheck.sh`, run as written over the whole tree, prints `FAIL: typecheck (exit 1)`. Its one failing check is `python-service: check: devscene-flow-host typecheck`, with 14 `mypy` errors, all uses of the removed `tests_pass` and `tests=` in suites this task leaves to later ones: `tests/test_terminal_round_starts.py` (Task 13), and `tests/test_terminal_round_observations.py`, `tests/test_terminal_review_gates_users_changes.py` and `tests/test_terminal_review_gates_agreement.py` (Task 14). They go once both tasks have landed; the whole-tree run of the Run gates phase verifies it.
- **Assumption:** `qa-tester` is scripted for typed drives alone, through the `tests` of `answers_in_a_terminal`, as in a task run. A headless round marks `R4` skipped and starts no tester. Reversible: one more agent in `RoundPlanningRun._plant_cli`.
- Beside the one new run, `test_round_planning_run.py` has two parametrised cases that prove the new names `UiPass`, `UiFindings` and `ledger-flip-R4` of `kill_at_commit` and `refuse_commit_of`. No other case covers them.
