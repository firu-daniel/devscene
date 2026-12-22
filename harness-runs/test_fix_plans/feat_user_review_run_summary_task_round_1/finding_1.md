### 1. Expect the run summary path once `R5c` is resolved and `R5` is open

**Site:** `devscene-flow-host/tests/test_engine_run.py` → the `parametrize` table of `test_the_setup_row_is_handed_the_open_steps_paths`, entry `(1, 11, ()),` with id `"r5c-resolved"`; and the module docstring sentence containing *"and with `R5c` resolved none"*.

**Failing test:** `devscene-flow-host/tests/test_engine_run.py` — `test_the_setup_row_is_handed_the_open_steps_paths` (the log's tail does not print the case id; the values it prints identify `r5c-resolved`)

**Class:** Wrong behaviour

**Failure:** If the `13j devscene-flow-host tests` gate runs `test_the_setup_row_is_handed_the_open_steps_paths`, then it fails with `AssertionError: assert [('state/run_.../feat_x.md',)] == [()]`.

**Quoted from the log:**

```
>       assert handed == [paths]
E       AssertionError: assert [('state/run_.../feat_x.md',)] == [()]
E         
E         At index 0 diff: ('state/run_summaries/feat_x.md',) != ()
E         Use -v to get more diff

tests/test_engine_run.py:2934: AssertionError
================= 1 failed, 4744 passed in 2123.82s (0:35:23) ==================
```

**Diagnosis** (new this round; no earlier log): the code is right and the test is out of date.

- `_round_ledger(1, …, resolved=11)` resolves every entry through `R5c` and leaves `R5` open.
- This branch's Task 3 (commit `b00addb6`) added `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` → `unfinished_summary_paths`, which names the run summary in exactly that window. `host/engine_run.py` → `_left_by_an_earlier_drive` returns it last, as step 3 of that module's docstring states, so a summary left uncommitted by an interrupted engine session does not park the relaunch.
- `tests/test_open_round_summary.py` and `tests/test_user_review_digest_interruptions.py` assert that behaviour. Task 3 did not edit `test_engine_run.py`, whose case still holds the earlier expectation.
- The other `()` case, `another-rounds-ledger`, stays correct: its ledger is not the active round's, so the paths are never computed.

**Fix** — in `devscene-flow-host/tests/test_engine_run.py` only; change no source file:

1. Beside `_ROUND_DIGEST_FILE`, add:

   ```python
   _ROUND_SUMMARY_FILE: Final = "state/run_summaries/feat_x.md"
   ```

2. In the parametrize table, replace `(1, 11, ()),` with these two entries, so the empty answer for a completed round stays covered:

   ```python
   (1, 11, (_ROUND_SUMMARY_FILE,)),
   (1, 12, ()),
   ```

3. In `ids`, replace `"r5c-resolved",` with, in the same position:

   ```python
   "r5c-resolved-r5-open",
   "r5-resolved",
   ```

4. In the module docstring, replace *"and with `R5c` resolved none"* with *"with `R5c` resolved and `R5` open the branch's run summary, and with `R5` resolved none"*. Drop the now-extra "and" before *"`R5c` open the branch's digest"* only if the list reads wrongly, and rewrap to the file's line length.
