### 3. Two flow host docstrings still give the round's end to the session

**File:** `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` (module docstring) — "or the session\nof a flow typed in a terminal, may leave modified"; and `devscene-flow-host/tests/ui_test_plan_drive_run.py` (module docstring) — "`## Override L` states"

Both docstrings describe the way of working this branch removes. The second plan review named both, and no task took them up.

- `open_round_summary.py` says that the session of a flow typed in a terminal may leave the run summary modified, and that writing and committing the section is "that session's". The flow host's completion step does both on every route now.
- `ui_test_plan_drive_run.py` says that `done_summary` follows `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L`, which this branch deletes, and that the session writes the Done summary's text. The rule the helper reproduces lives on in `devscene-run-report`'s `records/review_round_phases.py`: updated when a commit of the round has the UI-test plan's subject, nothing to add when it has none and the index exists, and no plan when the index is absent.

**Fix:**

1. In `open_round_summary.py`, replace the docstring's first paragraph with

   ```
   """`unfinished_summary_paths`: the run summary file a user-review round's completion step may leave
   modified when its process dies after writing the round's section and before the commit that ticks
   `R5`.
   ```

   In **What cannot be told apart**, replace "from the step's or the session's own" with "from the step's own", and re-wrap the paragraph to 100 columns. Under *Deliberately not covered*, replace

   ```
   - Writing the section and committing it: `host/run_complete_step.py`'s, or that session's.
   ```

   with

   ```
   - Writing the section and committing it: `host/run_complete_step.py`'s.
   ```

2. In `ui_test_plan_drive_run.py`, replace

   ```
   - `done_summary` is the arm the Done summary's UI-test plan bullet takes, by the rule
     `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L` states.
   ```

   with

   ```
   - `done_summary` is the form the **UI-test plan** line of the round's summary section takes, by the
     rule `devscene-run-report`'s `records/review_round_phases.py` states.
   ```

   and replace

   ```
   - The Done summary's own text: the session of a flow typed in a terminal writes it.
   ```

   with

   ```
   - The section's own text: `devscene-run-report`'s suite.
   ```

No code changes in either file.

**Verification:** `git grep -n "Override L" -- devscene-flow-host` prints nothing, and `bash scripts/python-service.sh --package devscene-flow-host lint` passes.
