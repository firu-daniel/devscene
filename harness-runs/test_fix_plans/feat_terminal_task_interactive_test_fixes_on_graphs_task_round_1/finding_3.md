### 3. Refuse a missing index at `pick` only when the last commit holds it

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`, `if not (root / self._index).exists():`.

**Failing test:** `devscene-flow-host/tests/test_terminal_gates_row.py` — `test_a_fail_is_planned_revised_fixed_and_gated_again_one_agent_a_call`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs `test_a_fail_is_planned_revised_fixed_and_gated_again_one_agent_a_call`, then it fails with `assert 'park' == 'handed_off'`, because the run asks `Re-run \`pick\`?` instead of running the next gate round.

**Log:**

```
tests/test_terminal_gates_row.py:424:
E       AssertionError: ['# A call failed at pick (pick_entry)
E         Raised by: task_run_gates pick (script-driven planning)
E         ## Q1 — Re-run `pick`?
E       assert 'park' == 'handed_off'
tests/test_terminal_gates_row.py:266: AssertionError
```

**Diagnosis:** New this round. Commit `3cc2ca71` (skeptic review finding 1) made `_before_pick` refuse with `INDEX_GONE_CAUSE` whenever the index is not on disk. The Run gates rows share that guard:

1. The last fix of gate round `j` is committed and the walk goes back to `pick`.
2. `host/terminal_gates.py` → `GuardedGatesFunctions.run` resolves the round again. With no open finding left it is now `j + 1`, so `_loop(j + 1)` guards the index of a round that has no test fix plan yet.
3. That index is rightly absent, but `_before_pick` refuses, so `host/run_gates.py` → `RunGatesFunctions._fix` never gets to answer `Completed(DONE_OUTCOME)` and the run parks.

The log prints this refusal in full where a round-1 fix has just landed: `state/test_fix_plans/feat_x_review_1_round_2.md is gone from disk. Put it back as the last commit holds it, then answer.` No commit ever held that round-2 file.

An index that is really gone is one `HEAD` still holds. An index `HEAD` does not hold was never written, and the wrapped function answers for it.

**Fix:**

- [ ] In `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`, import `committed_bytes` from `devscene_flow_host.records.git_tracked` and change the check in `_before_pick` to:

  ```python
  if not (root / self._index).exists() and committed_bytes(root, self._index) is not None:
      return INDEX_GONE_CAUSE.format(index=self._index)
  ```

  Leave the rest of the method as it is: `reopen_index_ticks` and `is_as_committed` both accept an index that is neither on disk nor in `HEAD`.
- [ ] In the same module's docstring, the `pick_entry` bullet, replace "its absence included" with wording that says an index the last commit holds and the disk does not refuses too, and that one neither holds is left to the function.
- [ ] In `devscene-flow-host/tests/test_terminal_loop.py` → `test_a_check_that_raises_is_the_calls_failure_and_names_no_machine_path`, the comment "An index that is gone from disk is refused before git is asked." becomes false. Remove that comment line; keep the planted index.

Keep `INDEX_GONE_CAUSE` and its wording: `devscene-flow-host/tests/test_terminal_tests_users_changes.py` → `test_a_rounds_list_gone_from_disk_is_asked_about` pins it, for an index that `HEAD` holds. Do not edit the failing test.
