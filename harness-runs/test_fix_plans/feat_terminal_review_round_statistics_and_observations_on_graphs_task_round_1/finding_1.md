### 1. Resolve the closing steps before the newer round in the fixes suite

**Site:** `devscene-flow-host/tests/test_terminal_fixes_users_changes.py` → `_assert_the_run_after_the_gates_starts_the_newer_round`, and the module docstring's bullet *"a newer review file, alone and with an edited task prompt"*.

**Failing test:** `devscene-flow-host/tests/test_terminal_fixes_users_changes.py` — `test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates`, cases `[before-the-screen-run-copy]`, `[before-the-screen-main-checkout]`, `[during-the-screen-run-copy]` and `[during-the-screen-main-checkout]`

**Class:** Wrong behaviour

**Failure:** If the test gate runs `test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates`, then all four cases fail with `AssertionError: no answer is scripted for devscene:statistics-plan-writer at write`.

**From the log** (the same for all four cases):

```text
tests/test_terminal_fixes_users_changes.py:957: 
tests/test_terminal_fixes_users_changes.py:905: in _assert_the_run_after_the_gates_starts_the_newer_round
tests/test_terminal_fixes_users_changes.py:305: in drive
tests/terminal_docs_run.py:194: in drive_session
tests/terminal_docs_run.py:268: in drive
tests/terminal_docs_run.py:304: in _plays
E       AssertionError: no answer is scripted for devscene:statistics-plan-writer at write
tests/terminal_docs_run.py:310: AssertionError
```

**Diagnosis** (new this round):

- The helper ticks only `RG`, commits the ledger, then drives with `until="fix_plan_writer"` and expects round 2's writer.
- `R5s` and `R5o` are still open in that ledger. On this branch a typed drive stays with the ledger's round until both are resolved: `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_round_under_way` returns true while either is open. Its docstring states the rule: *"changes nothing until `R5o` is resolved there"*.
- So the drive hands out round 1's statistics writer, for which the test scripts no answer. The product behaves as designed; the helper's setup is out of date.

**Fix** — test code only; do not change `engine_run.py`:

- [ ] In `_assert_the_run_after_the_gates_starts_the_newer_round`, directly after `round_.run.commit(LEDGER)` and before `action = round_.drive(until="fix_plan_writer")`, add `round_.run.resolve_closing_steps()`. That method of `devscene-flow-host/tests/round_planning_run.py` → `RoundPlanningRun` asserts that `R5s` and `R5o` are each open once, ticks them and commits the ledger. Keep every existing assertion.
- [ ] In the module docstring, replace the end of the newer-review-file bullet, *"the next `run` stays with the older round while its gates are open, and starts the newer one once a commit has `RG` resolved."*, with: *"the next `run` stays with the older round while its gates are open, and starts the newer one once commits have `RG`, `R5s` and `R5o` resolved."* Rewrap to the file's line length.
