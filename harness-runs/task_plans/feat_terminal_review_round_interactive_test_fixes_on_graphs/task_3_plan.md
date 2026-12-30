### Task 3 — Let the reviewed loop take answers by a row's own names

**Goal:** Have `run_entry_loop` make the fixes of a failed test round of a user-review round as it makes the round's other fixes, with the answers bound to the finding their question names.

**Depends on:** Task 1, whose graph `user_review_interactive_test_fixes` has the nodes of `user_review_fixes` without `close` and `close_push`; Task 2, which gives `review_test_round_fix_row(review_round, number)`, `names_review_test_round_fix(review_round, number)` and `names_a_review_test_round_fix(unit)`.

**What already holds.** With `LoopRequest.fix_items` and `terminal` set, the loop counts failed reviews from the review files, gives a failed review to the next implementer, screens every review file of the round before an agent goes out, keeps an interrupted fix's reviews and puts the rest of it back. `LoopRequest.own_unit` and `keeps_dispatch_count` exist. The one thing tied to row `UR-A` is `FixItemAnswers`' default `names`.

**Where this task stops.** Task 5 passes these fields. No headless drive runs this row.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/tests/test_terminal_loop.py`

**Work:**

- [ ] `FixItems` gets `names: Callable[[str], bool] = names_fix`, the test of which unit a question names. `TerminalLoop` takes it beside `fix_round`, and `fix_answers` hands it to `FixItemAnswers`. The headless branch of `_run_walk` hands it on too, so that the two routes read one field.
- [ ] Check that nothing else in the two modules assumes that a row with `fix_items` owns a ledger entry. With the last finding ticked, `decide_loop_entry` is `LoopDone` for a row with none, and an index that is not as `HEAD` holds it goes to `pick`, which asks. `_AFTER_COMMIT_NODES` may keep `close_push`, a node this graph lacks.
- [ ] Bring both docstrings in line: `fix_items` serves the fixes of a round's plan and those of its failed test rounds, and `names` tells their questions apart.
- [ ] Tests in `test_terminal_loop.py`, over the real graph and the new row, one for each thing no other case proves:
  - an answered blocker of Finding 1 of test round 1 is in that finding's next prompt, and in no prompt for Finding 1 of test round 2, nor for Finding 1 of test round 1 in another user-review round's label; its pair is used once that finding's commit landed;
  - failed reviews in test round 1's folder do not count for Finding 1 of test round 2, and the fifth failed review of a layer asks a question that names the finding, the test round and the user-review round, whose answer starts that count again;
  - a call killed at `pick` with a fix of this row open keeps the finding, and its reviews stay on disk.

**Verification:**

- `test_terminal_loop.py` passes, with the cases of the round's other fixes and of a task run's test fixes unchanged.
- `FixItems.names` defaults to `names_fix`, so a caller that passes no `names` behaves as before.
