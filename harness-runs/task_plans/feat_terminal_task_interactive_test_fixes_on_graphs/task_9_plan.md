### Task 9 — Drop the hand-over from what a call prints

**Goal:** Have `run` and `returned` of a task run end only when the run is over, stopped or asking, and say in each line and docstring that the fixes are the flow host's.

**Depends on:** Task 7, after which a typed `task` drive never sets `EngineOutcome.next_entry` and goes from a failed round through its fixes by itself; Task 8, whose `drive_session(fixes=…)` plays the implementers of the findings.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_run.py`
- `devscene-flow-host/tests/test_terminal_task_run.py`, `devscene-flow-host/tests/test_test_round_functions.py`, `devscene-flow-host/tests/test_interactive_tests_row.py`

**Work:**

- [ ] `terminal_run.py`: remove the `findings:` line, `NO_FINDINGS` and the imports only they use. `next:` stays for a user-review round's `R4`. Rewrite the docstring's passages on `task`: one call goes from a failed round to the first fix, and from the last fix to the next round.
- [ ] `flow_walker.py`: correct the docstring where it names the hand-over at a task run's `E`.
- [ ] `test_round_functions.py`: `FIX_LINE` becomes `E: round {number} has open findings; they are fixed one by one, then the open tests run again`. Correct the docstrings here and in `interactive_tests_run.py` that say that the session makes the fixes. No behaviour changes in either module. The question of `round_cap_park.md` stays as it is.
- [ ] `test_terminal_task_run.py`:
  - turn the case that goes from the last review's fix through two rounds to the gates into one that takes the implementer of each finding from an `action: dispatch`, with the heartbeat `[E · Finding 1 · <layer> · iter 0] → layer-implementer`, a number that goes on from the last tester's, and a prompt that names the finding's own file;
  - an implementer's blocker is an `ask`, and the answer is in the next prompt of that finding and in no other's;
  - a workflow change that has to be applied by hand is asked about and closes once it landed;
  - remove the cases and helpers of the old hand-over.
- [ ] Update the two other test files where they hold a changed text.

**Verification:**

- The three test files pass.
- `git grep -nE "NO_FINDINGS|session fixes" -- devscene-flow-host/src` prints nothing.
