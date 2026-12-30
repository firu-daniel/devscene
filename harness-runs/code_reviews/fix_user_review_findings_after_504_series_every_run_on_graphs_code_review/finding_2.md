### 2. A blocked test's cause noted in an earlier user-review round is never looked up

**File:** `devscene-run-report/src/devscene_run_report/records/blocked_causes.py` (`read_blocked_tests`) — "task_run = partial(_observed_cause, blocked_problem(test, None))"

For a user-review round, the observations are searched for two headings: this round's (`UI test <T> was blocked in user-review round <n>`) and the task run's (`UI test <T> was blocked`). An entry headed for an earlier round `<j>` is never read. If that entry is the only record of the cause, round `<n>`'s section says `cause not recorded in any artifact; it is in the run log`, while the committed observations file holds it. The task prompt says the section may claim that no cause is recorded *"only when no committed file holds one"*.

An earlier round's merged index is already searched, so the gap is limited to a test blocked in an earlier round that wrote no merged index. A round that runs its tests writes its own entry, so no ordinary run was found that reaches the gap. This was established by reading `host/test_observations.py` → `note_blocked`, not by running it, and it is why this is a Should Fix.

**Fix:**

1. In `read_blocked_tests`, replace the `if review_round is not None:` block with one that tries the earlier rounds, newest first, and then the task run:

   ```python
   if review_round is not None:
       earlier: list[int | None] = [*range(review_round - 1, 0, -1), None]
       places.extend(
           (observations, partial(_observed_cause, blocked_problem(test, number)))
           for number in earlier
       )
   ```

2. In the module docstring, replace item 4 with: "with a `review_round`, the observations' last entry headed `blocked_problem(test, <j>)` for each earlier round `<j>`, newest first, then the one headed `blocked_problem(test, None)`, the task run's."
3. In `devscene-run-report/tests/test_blocked_causes.py`, add a case with entries for `UI test 5 was blocked in user-review round 1`, `UI test 5 was blocked in user-review round 2` and `UI test 5 was blocked`, read with `review_round=3`. It asserts round 2's evidence. Add to the file's docstring rule that a round also reads the earlier rounds' entries before the task run's.

**Verification:** `bash scripts/python-service.sh --package devscene-run-report test tests/test_blocked_causes.py` passes, and the new case fails without step 1.
