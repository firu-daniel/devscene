### 3. Run the user's-changes cases once where the checkout proves nothing new

**File:** `devscene-flow-host/tests/test_terminal_review_closing_users_changes.py` (`_in_every_checkout`) — "main_checkout\", [False, True], ids=[\"run-copy\", \"main-checkout\"]"

**Problem.** The task prompt decides for this branch's tests: *"no duplicate proof [...] Add a combination only when it proves something no other case does, the existing cases of a task run and of the earlier parts of a round included."* It names the combinations of stop point, mode and file as the ones that cost the time.

This suite runs nearly every case twice, in a run copy and with the main checkout as the worktree. `test_a_change_of_a_steps_file_is_asked_about_while_it_stands` alone drives 20 whole rounds: five changes, committed or moved away, in two checkouts. The checkout decides none of what these cases assert. In `host/closing_files.py`, `host/terminal_closing.py`, `host/observations.py`, `host/statistics_step.py` and `host/observations_step.py`, the main checkout's path is used only to find the commit wrapper and to take machine paths out of a text, and no rule on whose a change is reads it. `test_terminal_closing_users_changes.py` already runs the same guard in both checkouts.

This was confirmed by reading those modules, not by removing the cases and breaking the code. It is a Should Fix: the suite is correct, and only costs more than the decision allows.

**Fix.** Keep the main checkout where it proves that the two steps work there, and run every other case in a run copy alone:

- `test_changes_the_steps_have_no_business_with_stay_as_the_user_has_them` keeps `_in_every_checkout`. It drives both steps to the hand-over.
- `test_a_change_of_a_steps_file_is_asked_about_while_it_stands` runs all ten of its cases in a run copy, and only `statistics-before` and `observations-before`, each committed, in the main checkout too. Write the twelve as one list of `pytest.param(change, commits_it, main_checkout, id=…)`.
- Every other test that takes `_in_every_checkout` loses the decorator and its `main_checkout` parameter, and plants its round with `main_checkout=False`.
- `_interrupted_everywhere` loses its `(False, True)` row. Replace it with a parametrization of `was_headless` alone.

In the module docstring, replace the sentence that opens *"Every case runs twice, in a run copy and with the main checkout as the worktree"* with one that says which cases run in the main checkout, and name `test_terminal_closing_users_changes.py` under *"Deliberately not covered"* as what holds the guard there for the others. Change no source module and no assertion.
