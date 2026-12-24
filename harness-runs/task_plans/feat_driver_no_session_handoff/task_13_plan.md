### Task 13 — Fail a run whose ledger has an open entry the driver does not run

**Goal:** `run_engine` either finishes a table, stops, or fails naming the entry it cannot run. It never hands off at an entry.

**Depends on:** Task 5 and Task 10, after which no row sets `next_entry`; Task 7, after which the setup row has already skipped an open `E` or `R4`; and Task 12, after which the docs-phase drive suites and `test_user_review_setup_drive.py` no longer end at an unowned open entry.

**The behaviour.** An open entry that no table row owns, met before an unresolved row or left when every row is resolved, is a `ValueError`. The command already turns that into exit `2`, one `run-driver: <cause>` line on stderr and the same cause in the run log, which the watcher records as a failed run. The screen's entry (`P0`, `R0`) keeps its exemption before a row, since the setup row writes it.

**What this task does not do.** `EngineOutcome.next_entry` stays, always `NEXT_DONE` on `handed_off`; Task 14 removes it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/phases.py` (docstring)
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_branch_review_drive.py`
- `devscene-flow-host/tests/test_skeptic_review_drive.py`
- `devscene-flow-host/tests/test_statistics_drive.py`
- the suites that build a `RunGatesOutcome` or `RowOutcome` with a third argument, where the type check names one

**Work:**

- [ ] `engine_run.py`: raise the fault from both places through one message constant naming the entry and the engine. Keep `_ended_fault` for an entry a row owns. Remove `next_entry` from `_RowResult` and the early return that handed off at it, so a `handed_off` row always starts the table again.
- [ ] Remove `next_entry` from `RunGatesOutcome` and `RowOutcome` and their docstrings.
- [ ] Rewrite the module docstring's rules 6, 7 and 9, its opening line, the `held` and `EngineOutcome` texts that name the engine session, and `phases.py`'s *"which the engine session runs"*: the entries with no row are skipped by the setup row. Change nothing about which pairs are held.
- [ ] `test_engine_run.py`: replace each hand-off at an entry. A case that used a shortened table plants the entries it does not own as resolved. Add, for the task and the user-review engine, an unowned open entry before a row and one after every row, each failing with the exact message and running no later row; and a row that ends with its own entry open, which is still the existing fault.
- [ ] The three drive suites: plant the entries their shortened tables do not own as resolved, and expect `done`.

**Verification:**

- The suites named above pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- One case drives the command's `main` over such a ledger and asserts exit `2`, empty stdout, and the entry's id in both stderr and the run log.
- `git grep -nE 'hand-off: next [A-Z]|next: [A-Z]|"handed_off", "[A-Z]|next_entry="[A-Z]' -- devscene-flow-host/tests` shows no drive that ends at an entry. The only hits allowed are the planted outcomes of `test_run_driver_command.py`'s `answer` cases, which Task 14 replaces, and a docstring saying such an answer is never given.

**Deviations from plan:**

- `tests/test_run_driver_command.py` is edited too: it holds the command-level case the Verification asks for, over an added entry `Z9`, since the full table owns every real entry the setup row does not skip.
- `test_statistics_drive.py`: the case with `Dd` open keeps its two drives. The first now expects the fault rather than `done`, so the suite still shows that no statistics are written while `Dd` is open.
- `test_engine_run.py`: the setup row skips an open `E` or `R4`, so the cases that ended there now go on to the next row. The case with `E` open before `Dd` is removed, as the one with `E` open before `G` covers the same skip.
- `test_engine_run.py`: `test_accepting_new_graphs_commits_no_tick_a_killed_drive_left` already failed before this task, on Task 7's skip. It now expects the skipped `R4` in the committed ledger.
