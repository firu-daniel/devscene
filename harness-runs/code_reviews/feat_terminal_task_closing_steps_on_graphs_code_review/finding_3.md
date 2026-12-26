### 3. Two docstrings of `devscene-run-report` still give a typed task run's summary to its session

**File:** `devscene-run-report/src/devscene_run_report/commands/run_summary.py` (module docstring) — "the run driver on a headless run, or the session of a flow" and "Committing the summary: the run driver, or the session of a flow typed in a terminal, commits it"; and `devscene-run-report/src/devscene_run_report/render/run_summary.py` (module docstring) — "Committing the file: the run driver, or the session of a flow typed in a terminal, commits it"

With this branch the flow host writes and commits the summary of a task run typed in a terminal, as it already did for a docs catalog run. Only the session of a user-review round typed in a terminal still calls the command and commits the file. The header of `cli/templates/scripts/run-summary.sh` was corrected on this branch, and `render/run_summary.py` was edited for `TASK_RUN_HEADING`, but these three sentences were left as they were.

**Fix:** three docstring edits, no code change.

1. In `commands/run_summary.py`, replace the opening sentence

   ```
   """The `devscene-run-summary` command: the run driver on a headless run, or the session of a flow
   typed in a terminal, calls it to write the run summary, and that session alone calls it to put back
   one that could not be committed.
   ```

   with

   ```
   """The `devscene-run-summary` command: the flow host, or the session of a user-review round typed in
   a terminal, calls it to write the run summary, and that session alone calls it to put back one that
   could not be committed.
   ```

2. In the same docstring, under *"Deliberately not covered"*, replace

   ```
   - Committing the summary: the run driver, or the session of a flow typed in a terminal, commits it
     through `--artifact run-summary`: together with the `D` tick on a task run and the `R5` tick on a
     round, and with no tick on a docs catalog run.
   ```

   with

   ```
   - Committing the summary: the flow host, or the session of a user-review round typed in a terminal,
     commits it through `--artifact run-summary`: together with the `D` tick on a task run and the `R5`
     tick on a round, and with no tick on a docs catalog run.
   ```

3. In `render/run_summary.py`, under *"Deliberately not covered"*, replace

   ```
   - Committing the file: the run driver, or the session of a flow typed in a terminal, commits it
     through `--artifact run-summary`.
   ```

   with

   ```
   - Committing the file: the flow host, or the session of a user-review round typed in a terminal,
     commits it through `--artifact run-summary`.
   ```

Every replacement line is within the package's 100-character limit.
