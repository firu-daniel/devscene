### Task 7 — End the older typed round suites where they ended before

**Goal:** The suites written for the earlier parts of a typed round prove what they proved before, and the command's own suite shows what the calls print at the round's end.

**Depends on:**

- Task 4: with `R5o` resolved the call goes on to the digest and the completion instead of answering `next: R5c`.
- Task 5: at the end the call prints `action: done` with no `next:`, then `summary: <path>` when `HEAD` holds the section of the ledger's round; a waiting later review file is one `note:` line, `the review file <path> waits: type <command> to start its round`.
- Task 6: `stops_after("R5o")` ends a typed drive by a `STOP` once that entry is committed, in `action: stopped` with `reason: stop`. `resolve_closing_steps` commits `R5s` to `R5` ticked, and a drive with nothing left then ends in `action: done`.

**Where this task stops.** It adds no case about the two steps but those of the command's suite. `test_terminal_round_observations.py` is Task 9's and `test_terminal_round_starts.py` is Task 10's.

### Targets

- `devscene-flow-host/tests/test_terminal_review_round.py`
- `devscene-flow-host/tests/test_terminal_review_closing_agreement.py`, `devscene-flow-host/tests/test_terminal_review_closing_interruptions.py`, `devscene-flow-host/tests/test_terminal_review_closing_users_changes.py`
- `devscene-flow-host/tests/test_terminal_review_docs_interruptions.py`, `devscene-flow-host/tests/test_terminal_review_docs_users_changes.py`
- `devscene-flow-host/tests/test_terminal_review_gates_interruptions.py`, `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py`
- `devscene-flow-host/tests/test_terminal_fixes_users_changes.py`, `devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py`

**Work:**

- [ ] In the nine suites other than `test_terminal_review_round.py`, end each drive that reached `next: R5c` inside `stops_after`, at the entry the suite is about. Where a case is about a drive with nothing left to do, use `resolve_closing_steps`. Leave a suite unedited where nothing in it moves, and report that.
- [ ] `test_terminal_review_round.py`: the whole output of the call that takes the statistics writer's return and ends the round; the `note:` lines of a digest and of a summary that were not written, not committed and not pushed, each round ending all the same; a failed completion check asked about and passed after its answer in the same session; a finished round typed again, with its note and its section's file.
- [ ] Correct each module docstring that says where a typed round's drive ends.

**Verification:**

- `git grep -nE "next: R5c|next: R5\b" -- devscene-flow-host/tests/test_terminal_review_*.py devscene-flow-host/tests/test_terminal_fixes_users_changes.py devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py`: no hit expects a hand-over there.
- Every edited suite passes. A case whose expectation moved for any reason but the round's end is reported as a deviation.
- No case is run twice for the two ends, with and without a stop.

**Deviations from plan:**

- `test_terminal_review_docs_users_changes.py` is unedited: each of its drives already ends inside `stops_after("R5d")`, and its docstring names no end that moved. It was not run here.
- In the three closing suites a typed drive now ends by a `STOP`, so its expectations gain the `STOP` entry and the commit of the observations at the call's end. Where such a drive noticed nothing before the observations' step, its section stands after the round's block, and a headless one's before it. That follows `host/observations.py`: a typed drive edits the file in place, a headless one writes its section anew before the held block.
- In `test_terminal_review_closing_interruptions.py` a typed drive that finds `R5o` committed is ended at the tick of `R5c`, as the headless one already was, because `resolve_closing_steps` needs all four entries open.
- In `test_terminal_review_closing_users_changes.py` two tests plant `R5c` and `R5` ticked by a suite-local argument, `nothing_after`, since `resolve_closing_steps` would tick the two steps the suite is about. One more drive, which starts with `R5o` landed, ends at the tick of `R5c`.
- `test_terminal_review_round.py` has one case the Work list does not name: the `note:` line of a waiting later review file, which Task 5 leaves to this task.
