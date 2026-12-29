### Task 5 — Prove what the calls print at a round's checks

**Goal:** `test_terminal_review_round.py`, which holds what each call of a typed round prints, holds it for the end-of-run checks too, and no longer asserts that they do not run.

**Depends on:** Task 4. A round's last call now runs the configured checks after `hand-off: next done`. It prints what they do as `note:` lines, then `action: done`, or `action: ask` with the question. The lines are the `Final`s of `host/end_of_run_step.py`: for example `<name>: running the check <script>`, `<name>: running the fix <script>`, `end-of-run fixes committed: <sha> <subject>` and `the push did not land: <value>`.

**What is there.** The `session` fixture configures one check, `planted`, whose script leaves a mark, and fails every case in which that mark appears. The script exits `0`. Every case that reaches the round's end now runs it.

### Targets

- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] Turn the fixture's assertion round: the mark is there exactly when a call of the case reached the round's end. A hand-over at `R4`, a stop and a question before the end run no check. Update the module docstring to match.
- [ ] Add the check's note to the literals of the calls that end a round, also of a finished round typed again, whose last note stays `the run was already finished`.
- [ ] One case for a check that fails, is fixed and whose commit's push fails: the whole output names the check, the fix, the commit and the push that did not land, and still ends in `action: done` with the `summary:` line.
- [ ] One case for a check that still fails: the call ends in `action: ask`, with no `summary:` line and no note about a waiting review file while one waits. After the answer, the `then:` command ends in `action: done`, with that note, with the answered pair archived and without `the run was already finished`.
- [ ] A round that ends with no check configured prints what it printed before this branch. Take the check out of the main checkout's configuration in one existing whole-output case rather than add a new one, and leave the rest of the file with the check.

**Verification:**

- `test_terminal_review_round.py` passes, with no case that reaches the end left without the check's note.
- The other questions of the checks are raised by the same code for every engine and have their cases in `test_end_of_run_step.py` and `test_end_of_run_parks.py`. None is repeated here.
- No case starts an agent session: the fixture's assertion on the `claude` mark stays.
