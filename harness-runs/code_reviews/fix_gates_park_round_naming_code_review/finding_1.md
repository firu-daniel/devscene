### 1. The `commit_test_fix_plan` docstring still says a committed non-answer plan always reads complete

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_gates.py` (module docstring, the `commit_test_fix_plan` bullet) — "committed non-answer plan with no open entry reads complete"

This branch corrects that assumption in `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` (the `_gates_park` logic and its docstring), but the sibling module's rule still states it:

> When round `j`'s index is not a file and round `j − 1`'s is tracked and unmodified, round `j − 1`'s commit already landed — a committed non-answer plan with no open entry reads complete — and no wrapper runs.

It is false on the route the new test `test_a_not_fixable_plan_after_an_answered_error_park_parks_on_round_one` drives. There the plan is written without the `Park answer:` clause, has no entry, and still reads as pending an answer once committed, because an earlier answered park names the index path. The round then stays `j`.

The code is right and needs no change. On that route round `j`'s index is a file, so a repeated call takes the docstring's "Otherwise" path: the wrapper reports nothing to commit and the landed index is read again. Only the sentence is wrong. This was confirmed by reading `_commit_plan`, `_landed` and `resolve_gate_round`; no probe re-ran `commit_plan` after its commit on that route.

**Fix:** in the module docstring, replace the parenthetical

```
a committed non-answer plan with no open entry reads complete
```

with

```
a committed plan with no open entry reads complete unless it is pending an answer, when the round is still `j` and its index is a file
```

and re-wrap the bullet to the file's 100-column limit. Change no code and no test.
