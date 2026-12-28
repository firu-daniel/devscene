### 4. The two row suites repeat the user's-change proof over a full product of three choices

**File:** `devscene-flow-host/tests/test_terminal_review_complete_row.py` (`test_the_users_change_is_asked_about_and_the_section_is_committed_once`) — `@pytest.mark.parametrize("node", ["write", "commit"])`; and `devscene-flow-host/tests/test_terminal_review_digest_row.py` (`test_the_users_change_is_asked_about_and_the_block_is_committed_once`) — the same three decorators

Each test runs eight cases: the node the question is asked at, whether the change still stands after the first answer, and whether the user commits it or puts it back. The task prompt's `## Decided` forbids this: *"Add a combination only when it proves something no other case does"*.

Five of the eight prove nothing of their own:

- The four `write` cases are held through the whole command by `test_terminal_review_end_users_changes.py` → `test_a_change_of_a_steps_file_is_asked_about_while_it_stands`, whose `digest-before` and `summary-before` cases ask, ask again while the change stands, and then settle it both ways.
- With `node` at `commit` and `stands` true, the second question is already asked at `write`, as the test's own comment says. Settling that one both ways repeats the same proof, so one of the two is enough. It is also the case that checks, by its `Raised by:` line, that a question is raised at `write`.

Three are worth keeping: a question at `commit` settled at once by a commit, the same settled by putting the file back, and a question at `commit` asked again at `write`.

This was found by reading the two suites side by side; no mutation run was made to confirm it.

**Fix:** in both files, replace the three decorators and the `node` parameter by one list, and drop the `node == "write"` arm.

1. The decorators become

   ```python
   @pytest.mark.parametrize(
       ("stands", "committed"),
       [(False, True), (False, False), (True, False)],
       ids=["committed", "put-back", "asked-again"],
   )
   ```

   and the signature loses `node: str`.

2. In `test_terminal_review_complete_row.py`, the block from `if node == "write":` through its `else:` arm becomes

   ```python
       with monkeypatch.context() as patched:
           _edits_after_the_write(patched, run)
           run.asks(1, "commit", ())
   ```

   and the narration assertion becomes

   ```python
       assert (_RERUN in run.lines) is not stands
   ```

3. In `test_terminal_review_digest_row.py`, the same block becomes

   ```python
       with monkeypatch.context() as patched:
           _edits_after_the_write(patched, run)
           run.asks(3, "commit", ())
   ```

   and the narration assertion becomes

   ```python
       assert (_REWRITE in run.lines) is not stands
   ```

Everything else in both tests stays, the comment on the second question included. The module docstrings stay true.

**Verification:** `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_terminal_review_complete_row.py tests/test_terminal_review_digest_row.py`
