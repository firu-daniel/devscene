### Task 3 — Run the round's statistics row in a typed round

**Goal:** `run_review_statistics_row` drives a typed round's branch statistics over the headless graph, functions and prompt. It hands the writer to the session, asks before it touches a change of the user's, and commits with `R5s` ticked.

**Depends on:** Task 2: `guarded_functions(request, functions, review_round=<n>)` asks before `commit_statistics`. `users_closing_changes` counts an uncommitted statistics file as the run's while its noted digest matches, or while no digest is noted and the round's walk is saved at `write` or `commit`.

**What is there.**

- `host/statistics_run.py` → `run_statistics_row` does this for a task run: the guard, `asked_before_agent` before a walk that would start at the writer, `ScreenedExecutor`, `_RecordedWriter`, and `hold` with `note_consumed` on `AgentsNeeded`. `statistics_executor` builds the executor for both engines.
- `ScreenedExecutor` takes `require_screened`. A round's check is `require_screened_fixes` with the round's number; the default is the task run's.
- `run_review_statistics_row` discards a walk saved as a `Call` at `commit` while `R5s` is open in `HEAD`, so the writer goes out again. A typed round keeps that rule.
- A round's other typed rows are given the ledger's round as `round_number` and raise a `ValueError` without it (`host/review_docs_run.py` → `NO_ROUND_NUMBER`).

**Where this task stops.** The engine does not run the row in a typed round yet: that is Task 5.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_statistics_run.py`
- `devscene-flow-host/tests/test_terminal_review_statistics_row.py` (new)

**Work:**

- [ ] `statistics_run.py`: move what a typed row does around `run_single_row` into one function both rows call, with the ledger entry, the round and the input check as arguments. `run_statistics_row` keeps its signature and behaviour. `statistics_executor` takes `require_screened`, the task run's check by default.
- [ ] `run_review_statistics_row` takes `round_number: int | None = None`. With a `terminal`, `None` is a `ValueError`; without one it is not read.
- [ ] With a `terminal`, the user's changes are checked before the walk at `commit` is discarded, because the saved walk is what shows a headless drive's file to be the run's. A refusal asks at `write` and leaves the walk as it is. After the answer the check is made again, then the walk is discarded and the writer goes out.
- [ ] Update both module docstrings.

**Verification:**

- `test_terminal_review_statistics_row.py`, over the real `user_review_branch_statistics` graph and a planted repository, with what a round does differently from a task run:
  - the prompt as a literal, the return taken by a new call, one commit `chore: Update branch statistics for feat_x` with `R5s` ticked;
  - a writer that leaves the file as `HEAD` holds it: a note, `R5s` ticked alone;
  - a walk saved at `commit` with `R5s` open: no question over the run's own file, and the writer out again; with an edit of the user's in it, a question first, and the writer after the user committed it;
  - a review file edited since it was screened stops the writer from going out and does not stop an owed return; a newer review file stops nothing.
- What the shared function does alike for both rows stays proved by `test_terminal_statistics_row.py`, which needs no edit and no copy of its cases here.
- Without a `terminal` the row behaves as before, so `test_review_statistics_run.py` needs no edit.

**Deviations from plan:**

- That `test_terminal_statistics_row.py` and `test_review_statistics_run.py` still pass unedited rests on reading the code: this unit did not run them. Deferred to the Run gates phase.
