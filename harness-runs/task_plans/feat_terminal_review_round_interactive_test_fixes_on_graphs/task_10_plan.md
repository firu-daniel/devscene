### Task 10 — Take the hand-over out of the suites' stand-in

**Goal:** Have the stand-in session read only the lines a call can still print, so that a `next:` or a `findings:` line fails the case that meets it.

**Depends on:** Task 9, after which no call prints either line.

**Where this task stops.** It changes how a suite states that the run ended, never what the case plays. A case that expects a hand-over at `R4` belongs to Tasks 11 to 15; this task only removes the field from its assertion.

### Targets

- `devscene-flow-host/tests/terminal_docs_run.py`
- Every file under `devscene-flow-host/tests/` that reads `next_entry` or `findings` of an `Action`. The first search of the verification lists them; `test_terminal_tests_agreement.py`, `test_terminal_round_starts.py` and `test_terminal_docs_phase_interruptions.py` are among them.

**Work:**

- [ ] Remove `Action.next_entry` and `Action.findings`, and the two keys from `read_action`, which already fails on any line it does not know. Correct the docstring.
- [ ] Replace each assertion that an ended run handed no entry over, such as `(action.kind, action.next_entry) == ("done", None)`, with the one on `kind` alone. Where a tuple also holds `summary`, keep that part.

**Verification:**

- `git grep -nE "\.next_entry|next_entry=|action\.findings" -- devscene-flow-host/tests` prints nothing.
- The package's typecheck passes, which finds every use of a removed field.

**Deviations from plan:**

- **Assumption:** the three assertions on `action.findings` went with the field, and `_assert_handed_over` of `test_terminal_round_tests_interruptions.py` lost the two parameters only that assertion read. Reversible: Task 13 rewrites the cases that call it.
- Ten cases of the edited files fail, each with `no answer is scripted for devscene:layer-implementer at implement`, raised inside the drive before the changed assertion. Each still plays the hand-over at `R4`, which Tasks 11 to 15 replace: `test_terminal_round_observations.py` (1, Task 11), `test_terminal_round_tests_agreement.py` (2, Task 12), `test_terminal_round_tests_interruptions.py` (3, Task 13), `test_terminal_round_tests_users_changes.py` (2, Task 14), `test_terminal_round_tests_takeover.py` (2, Task 15).
- Evidence downgrade: the single-file runs of 16 edited suites were moved to the background at the 600-second limit, so they count as not run. That their changed assertions hold rests on the typecheck and on reading; the Run gates phase's suite verifies them. They are `test_task_planning_run.py`, `test_terminal_closing_interruptions.py`, `test_terminal_closing_users_changes.py`, `test_terminal_docs_phase_interruptions.py`, `test_terminal_docs_phase_users_changes.py`, `test_terminal_gates_interruptions.py`, `test_terminal_gates_users_changes.py`, `test_terminal_observations_agreement.py`, `test_terminal_review_checks_interruptions.py`, `test_terminal_review_checks_users_changes.py`, `test_terminal_review_closing_users_changes.py`, `test_terminal_review_docs_interruptions.py`, `test_terminal_review_end_interruptions.py`, `test_terminal_review_end_users_changes.py`, `test_terminal_review_gates_interruptions.py` and `test_terminal_review_gates_users_changes.py`.
