### Task 7 — End the older typed round suites where they ended before

**Goal:** The suites written for a typed round's gates and documentation phase prove what they proved before, and the command's own suite shows what a call prints for the two new steps.

**Depends on:** Task 5: with `R5d` resolved the call goes on to the statistics writer instead of answering `next: R5s`, and hands over at the first open entry after `R5o`. Task 6: `stops_after("R5d")` ends a typed drive by a `STOP` once that entry is committed; inside it a round ends in `action: stopped`, `reason: stop`.

**Where this task stops.** It adds no case about the two steps but those of the command's suite. Tasks 8 and 10 to 13 write the rest. `test_terminal_round_observations.py` is Task 8's and `test_terminal_round_starts.py` is Task 10's.

### Targets

- `devscene-flow-host/tests/test_terminal_review_round.py`
- `devscene-flow-host/tests/test_terminal_review_docs_agreement.py`, `devscene-flow-host/tests/test_terminal_review_docs_interruptions.py`, `devscene-flow-host/tests/test_terminal_review_docs_users_changes.py`
- `devscene-flow-host/tests/test_terminal_review_gates_agreement.py`, `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py`, `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py`
- `devscene-flow-host/tests/test_terminal_ui_test_plan_agreement.py`

**Work:**

- [ ] In the seven suites other than `test_terminal_review_round.py`, end each drive that reached `next: R5s` inside `stops_after`, at the entry the suite is about. Where a case is about a hand-over with nothing left to do in the phase, plant `R5s` and `R5o` resolved instead, so that the drive still ends in `action: done`.
- [ ] `test_terminal_review_round.py`: what the calls print from the documents to the hand-over. One `dispatch` with the statistics writer, its heartbeat and return file; then `action: done` with `next: R5c`; the `note:` lines of a writer that wrote nothing and of a commit that was refused; and with every entry resolved, `summary:` as before.
- [ ] Correct each module docstring that says where a typed round's drive ends.

**Verification:**

- `git grep -nE "next: R5s|\"R5s\"" -- devscene-flow-host/tests/test_terminal_review_*.py devscene-flow-host/tests/test_terminal_ui_test_plan_agreement.py`: no hit that expects a hand-over at `R5s`.
- Every edited suite passes. A case whose expectation moved for any reason but the run's end is reported as a deviation.
- No case is run twice for the two ends, with and without a stop.

**Deviations from plan:**

- `round_planning_run.py`, no target of this task, gained `resolve_closing_steps`, which commits `R5s` and `R5o` ticked. Three suites plant that state, so it has one owner.
- `test_terminal_ui_test_plan_agreement.py` is not edited: every drive of it ends at `R4`, and its `R5s` hits are the entries its ledgers have open.
- Expectations that moved for a reason besides the run's end, all because `R5o` is planted resolved: a session that finds the phase over after a killed headless drive now commits the observations that drive left, so they are no longer uncommitted (`test_terminal_review_docs_interruptions.py`, `test_terminal_review_gates_interruptions.py`). For the same reason `test_a_round_past_the_phase_started_again_leaves_a_later_steps_files_alone` types the command once more before it plants the later files.
- `test_terminal_review_round.py`: the case of a round typed again past its gates no longer ticks `R5s` by hand to reach `next: R5o`, an end no drive has now.
