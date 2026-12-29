### Task 4 — Run the checks at the end of a typed round

**Goal:** `flow-walker.sh run` and `returned` with `--engine user_review` go from the round's last closing step to the configured checks in the same call, and the round stays at work until they have passed, whichever route reached its end.

**Depends on:**

- Task 1: `host/round_at_work.py` holds `note_checks_owed(repo_root, state_dir, branch)`, `note_checks_passed(repo_root, state_dir, branch)` and `round_is_finishing(repo_root, state_dir, branch, graph, *, push_answered)`, which holds with `R5` resolved in `HEAD` while the record says the checks of that round are owed.
- Task 2: `end_drive(…, ends_round: bool = False)` records *passed* after a clean end, and with `users_checkout` drops an older run's record first.
- Task 3: `runs_closing_changes(…, review_round: int | None = None)`.

**What is there.**

- `commands/terminal_run.py` → `_observed` returns before `end_drive` on every engine but `task`.
- `host/engine_run.py` → `_note_rounds_end` calls `note_checks_passed` at a round's hand-off, on both routes, before any check has run.
- `_run_start` already asks `round_is_finishing`, and `commands/terminal_run.py` → `_header_at_work` asks it for the observations. Both follow the record with no change of their own.
- The checks start no agent and are not a row of the table. No graph file changes, because that would change the digest every running round has recorded.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `engine_run.py`, on both routes: call `note_checks_owed` before the round's completion row runs, so that a call killed right after the commit of `R5` leaves it, and again at the hand-off with no entry open, in place of `note_checks_passed`, so that a round whose `R5` the user ticked and committed has it too. An `OSError` or a `RecordError` of either is ignored, as today. The engine never records *passed*.
- [ ] `engine_run.py`: a typed round's hand-off has `already_finished` only when no row ran and the round owed nothing before this hand-off, by `round_is_finishing` asked before *owed* is written. So a call that only finishes the checks of an interrupted round does not say that the round was already finished. A task run's `already_finished` does not change.
- [ ] `terminal_run.py`: after a round's hand-off with no entry open, `_observed` goes on to `end_drive` as for a task run, with `users_checkout`, with `own_changes`, given `review_round`, the ledger's round, and with `ends_round`. Its `consumed` goes to `note_consumed`. The note that a newer review file waits, the summary and `ALREADY_FINISHED` keep their conditions, so none is printed when the checks end in a question.
- [ ] `run_driver.py`: pass `ends_round` for the `user_review` engine. Nothing else of a headless round changes: it still goes by the newest review file.
- [ ] Update the docstrings of the four modules. In `terminal_run.py` and `flow_walker.py`, a round ends with the checks; in `engine_run.py`, until when a round is at work and what `already_finished` means.

**Verification:**

- `test_engine_run.py`:
  - after a typed and after a headless hand-off with no entry open, the record says *owed*;
  - a drive killed right after the completion row's commit left *owed*, and the next typed drive beside a newer review file goes on with the ledger's round;
  - a typed drive over a round that owes its checks hands off with `already_finished` false, and over one whose checks have passed, or that has no record, with true.
- Existing cases that expect a round's end to be recorded at the hand-off are changed to the new meaning, not kept beside new ones.
- `git grep -nE "no end-of-run|No end-of-run|never runs on this engine" -- devscene-flow-host/src` finds no sentence that says a typed round gets no checks.
- Reading `_observed`: a round handed over at `R4`, or stopped or parked before its end, still returns before `end_drive`.
- What the calls print is Task 5's, and whole rounds are Tasks 6 to 9's.
