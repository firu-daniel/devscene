### Task 19 — Document a round's tests in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how the flow host runs the interactive tests of a user-review round typed in a terminal, what it keeps, what the session still does, and what cannot be told apart.

**Depends on:** Tasks 2 to 11, whose modules it describes: `records/ui_test_rounds.py` → `read_review_test_round`, `records/ledger.py` → `round_start_commit`, `host/qa_scope.py`, `host/test_results.py`, `host/round_test_report.py`, `host/test_observations.py`, `host/test_round_functions.py`, `host/interactive_tests_run.py`, `host/phases.py`, `host/engine_run.py`, `host/round_closing_observations.py`, `commands/terminal_run.py`. Tasks 15 to 18, whose suites it names.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal**, a new item on the interactive tests. It states only what differs from **The interactive tests** of a task run and points there for the rest: whose test rounds count and why the ledger's commit is the boundary; the three-round limit counted per user-review round; the round line in each question; the one hand-over, at `R4` with `findings:`; the results and report records of a round; a mark the user commits at `R4`.
- [ ] The user's changes: the flow host's commits take the run's own files alone, with the cases of a task run that cannot be told apart. The session's commits of the fixes take every changed file in the checkout, the user's included.
- [ ] The observations and the report: which entries the row adds, that three or more failed rounds are derived at the round's end, that a session notes its fixes alone, and that the call ending the round prints what stayed blocked.
- [ ] `## The command line` and the tables: the `findings:` line, the wait and the server a `run` stops, now for `user_review` too; the phase table's new row; the modules in the lists of `records` and `host`; check 24 for both flows; and the item on `run` and `returned` under `## Differences from flow-walker.sh`.
- [ ] Sweep with `grep -nE "R4|[Ii]nteractive tests" devscene-flow-host/README.md`: each sentence that gives a round's tests, or the tick of `R4`, to the session is corrected. What a headless round does stays.

**Verification:**

- Every module, function, file and suite named in the new text exists.
- No sentence says that a session starts a server, picks a test, commits a pass or ticks `R4`.
