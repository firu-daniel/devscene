### Task 3 — Name a round's own leftovers for the checks

**Goal:** `runs_closing_changes` answers for a user-review round too, so that a closing file whose commit was refused in the round does not hold up a first end-of-run fix, unless the user has changed it since.

**What is there.** In `host/closing_files.py`, `users_closing_changes` takes `review_round` and hands it to `_told_apart`, which then recognises a round's block in the observations and the sections of rounds 1 to `review_round` in the summary. `runs_closing_changes` does not take it, because only a task run called it. Without it a round's uncommitted section counts as the user's.

**Where this task stops.** Task 4 calls it as `runs_closing_changes(…, review_round=<the ledger's round>)`. `None` stays the default and keeps a task run's answer.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/closing_files.py`
- `devscene-flow-host/tests/test_closing_files.py`

**Work:**

- [ ] `runs_closing_changes` takes `review_round: int | None = None` and passes it on.
- [ ] Confirm by reading that nothing on this path takes `RefusalStore`'s lock: the end-of-run step calls it while it holds that lock.
- [ ] Docstring: both functions take `review_round`. Add to what counts as the user's: statistics whose commit a headless drive was refused, once the row's walk is past its commit, because only a drive typed in a terminal notes their digest.

**Verification:**

- `test_closing_files.py`: with `review_round`, one case in which the round's uncommitted section, its uncommitted observations block and a noted statistics file are all named as the run's; and one in which a line the user added to the summary outside the run's sections takes that file out and leaves the others in.
- The rules file by file are already proved through `users_closing_changes`, which shares `_told_apart`. Do not repeat them for this function.
