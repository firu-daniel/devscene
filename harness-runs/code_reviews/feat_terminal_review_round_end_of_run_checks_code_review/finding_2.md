### 2. The asked-again case of the checks interruptions suite repeats what three existing cases prove

**File:** `devscene-flow-host/tests/test_terminal_review_checks_interruptions.py` (`test_a_question_a_session_left_open_is_asked_again_with_nothing_run`)

The task prompt decides: "Add a combination only when it proves something no other case does, the existing cases of a task run, of a docs catalog run and of the earlier parts of a round included." This case types the command twice over an open question of the checks and asserts that the second call asks again, changes no file and starts no agent. Each part is already proven:

- `test_terminal_review_round.py` → `test_a_check_that_still_fails_is_asked_about_and_the_round_ends_after_its_answer` types the command again over this same question in a round ("Typed with the question still open, nothing is driven").
- `test_terminal_review_end_interruptions.py` → `test_a_question_left_open_is_asked_until_it_is_answered`, its `held-push-of-the-section` and `asked-again` case, compares every file and the started agents for a round whose `R5` is already committed.
- `test_terminal_closing_interruptions.py` → `test_a_question_left_open_is_asked_until_it_is_answered`, its `check-still-fails` and `asked-again` case, does the same for this question in a task run.

The code is shared too: `commands/terminal_run.py` → `terminal_call` answers `ask` before it drives anything, on every engine.

This was confirmed by reading those cases and `terminal_call`; the suite was not run with the case removed.

**Fix:** in `devscene-flow-host/tests/test_terminal_review_checks_interruptions.py`:

1. Delete `test_a_question_a_session_left_open_is_asked_again_with_nothing_run`.
2. Delete the helper `_files`, which only that case uses. Keep `_assert_asks`, which other cases use.
3. In the module docstring, replace the bullet

   ```
   - the question about a check that still fails: left open by a headless drive and asked by a session,
     left open by a session, answered, and gone on from by a headless drive, and asked again by the
     next command with nothing run in between;
   ```

   with

   ```
   - the question about a check that still fails: left open by a headless drive and asked by a session,
     and left open by a session, answered, and gone on from by a headless drive;
   ```

4. In the docstring's "Deliberately not covered, with what proves each" list, add:

   ```
   - A question a session left open and asked again by the next command, with nothing run in between:
     `test_terminal_review_round.py` →
     `test_a_check_that_still_fails_is_asked_about_and_the_round_ends_after_its_answer`, and with
     every file compared `test_terminal_review_end_interruptions.py` →
     `test_a_question_left_open_is_asked_until_it_is_answered`.
   ```

Then run the edited file:

```
bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_terminal_review_checks_interruptions.py
```
