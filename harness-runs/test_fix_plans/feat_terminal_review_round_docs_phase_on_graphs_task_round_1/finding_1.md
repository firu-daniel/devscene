### 1. The `signalled` stand-in for `run_review_docs_row` rejects `round_number`

**File:** `devscene-flow-host/tests/test_user_review_docs_interruptions.py` (`_halted_at_the_docs_row`, inner function `signalled`) — "async def signalled(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome:"

**Failing test:** `devscene-flow-host/tests/test_user_review_docs_interruptions.py` — `test_a_halt_before_the_answer_is_read`, in all four cases: `[state/PAUSE-pause-with-documents]`, `[state/PAUSE-pause-without]`, `[state/STOP-stop-with-documents]`, `[state/STOP-stop-without]`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs `test_a_halt_before_the_answer_is_read`, then all four cases fail with `assert (2, '', "run-...nd_number'\n") == (3, 'stopped: pause\n', '')` (`'stopped: stop\n'` in the two STOP cases).

**From the log** (the PAUSE cases; the STOP cases differ only in the expected `'stopped: stop\n'`):

```
E       assert (2, '', "run-...nd_number'\n") == (3, 'stopped: pause\n', '')
E         At index 0 diff: 2 != 3
tests/test_user_review_docs_interruptions.py:523: AssertionError
```

**Diagnosis:** New this round. On this branch `run_review_docs_row` (`devscene-flow-host/src/devscene_flow_host/host/review_docs_run.py`) gained the keyword `round_number: int | None = None`, and its caller `_run_review_docs_row` (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py`) now always passes `round_number=number`, which is `None` in a headless drive. The test replaces `engine_run.run_review_docs_row` with `signalled`, which still has the old signature. The call therefore raises a `TypeError` for the unexpected keyword, before `signalled` writes the PAUSE or STOP file. The driver reports that as an internal error with exit status `2`; the log's truncated stderr ends in `nd_number'`, which matches. The source code is correct; only the stand-in is out of date.

**Fix:** in `_halted_at_the_docs_row`, make `signalled` accept `round_number` and forward it:

```python
    async def signalled(
        request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None
    ) -> RowOutcome:
        run.write(signal, "")
        return await run_review_docs_row(
            request, worked_in_this_drive=worked_in_this_drive, round_number=round_number
        )
```

Leave the test's assertions, `run_review_docs_row` and `_run_review_docs_row` unchanged. This is the only stand-in to change: `_fake_single_row`'s wrapper for the same row in `devscene-flow-host/tests/test_engine_run.py` already accepts `round_number`.
