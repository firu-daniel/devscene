### 1. A typed round commits the user's uncommitted edit of the improvement observations without asking

**Files:**
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → `SetupFunctions._check_tree`, "committed_by_the_drive"
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` → `run_setup`, "functions: FunctionHost = SetupFunctions(", which builds the object that runs the check
- `docs/cli.md` → **A user-review round typed in a terminal.**
  - site A: the bullet **Your own changes.** — "The task prompt is then committed alone, and the review file with the finished plan."
  - site B: the same bullet — "The run asks about any other file git tracks only when you type the command or answer a question."
  - site C: the bullet **When the run cannot tell your edit from its own.** — its list of cases

**Class:** Wrong behaviour
**Failure:** If a user with an uncommitted edit in the tracked `<stateDir>/improvement_observations/<branch>.md` types `/devscene:branch-start-user-review-fix-autonomous`, then `check_tree` reports an unmodified tree, no question is asked, and the round's `R5o` commit puts the user's edit in `HEAD`.

**The problem**

The task prompt of this branch requires: "A change of the user's that the run did not make is neither discarded nor committed, in the files these steps write, the lessons ledger included, as in any other file." The documentation may list only "the cases in which the run cannot tell the user's change from its own".

This is a regression. On `origin/dev`, `plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5, **Tree-state precondition.** says: "Halt if any **tracked** file is modified — i.e. any `git status --short` line **not** beginning with `??`". Its one exception is `<state_dir>/run_summaries/<branch>.md`. This branch replaced that step with the setup row, whose `_check_tree` leaves out the observations file and the run reports record.

For the observations the run can tell whose the edit is: `Observations.users_edit` (`devscene-flow-host/src/devscene_flow_host/host/observations.py`) compares the file with `HEAD` and with the entries the run's record holds. Nothing asks it on this path:

- `_check_tree` drops the file from the modified ones, whoever changed it.
- At `R5o`, `Observations.hand_over` keeps whatever text the file holds, and does not call `users_edit`. The session then commits the whole file.
- When that commit is refused and the file was tracked, `plugin/instructions/improvement_observations_instructions.md` → `## Commit mechanics` has the session put it back to its committed content, so the edit is lost.

**The two other records: the run cannot tell**

- **The run reports record, `<stateDir>/run_summaries/<branch>_reports.json`.** `_check_tree` leaves it out, and `commit_run_reports` (`devscene-flow-host/src/devscene_flow_host/host/run_reports.py`) commits it whenever it differs from `HEAD`. A call that ends with agents needed leaves the run's own change in it uncommitted, and no file records which bytes the run wrote. It stays as it is and is documented.
- **The flow-progress ledger.** The setup graph writes and commits it before `check_tree`, and a new round replaces the old one. A killed call can leave the run's own change in it uncommitted, and nothing records whose a change is. It stays as it is and is documented.

`docs/cli.md` says this of a task run already, in **A task run typed in a terminal.**, but the section for a round does not.

**Site A is also wrong for a review file that is already committed.** `_commit_rescreened` (`devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`) commits every changed tracked input in one call. `devscene-flow-host/tests/test_terminal_round_agreement.py` → `test_a_review_file_that_was_committed_and_then_edited` covers the case. Only a review file no commit holds yet waits for the plan's commit.

**Proof.** A probe over the branch's own test harness (`RoundPlanningRun`, run with `bash scripts/python-service.sh --package devscene-flow-host probe <file>`) planted a finished task run, added one line to the tracked observations file, typed a round and closed `R5o` as the suite's stand-in session does:

- no question file was written, and the round reached its committed plan;
- after `R5o` the user's line was in `HEAD`, and `git status` was clean;
- the same probe with an edit in `src/a.py` did park with a question, so the check itself works.

The old command's step, the ledger, the run reports record and the refused commit were confirmed by reading, not by running them.

**Fix**

1. **`setup_functions.py`.** Give `SetupFunctions.__init__` a keyword parameter `observations_edited: Callable[[], bool] | None = None` and keep it. In `_check_tree`:
   - always leave out the run reports record, as now;
   - leave out the observations file when `observations_edited` is `None` or returns `False`;
   - otherwise let it be named like any other modified tracked file, the interrupted paths still applying.

   Call `observations_edited` only when `modified_tracked_files` names the observations file. A `RecordError` it raises then becomes the function's existing `Failed("agent", …)`. Update the `check_tree` bullet of the module docstring to state this rule.

2. **`setup_run.py`.** In `run_setup`, pass `observations_edited=request.observations.users_edit` when `terminal is not None and request.engine == USER_REVIEW_ENGINE`, else `None`. The observations are started or resumed before the setup row runs, so the call only reads. A headless run, a task run and a docs catalog run keep their behaviour. Add the rule to the module docstring. Change no graph file: `modified` already parks at `<ask>` and re-runs the check on the answer.

3. **Leave `hand_over` and the session's commit as they are.** The check runs each time the command is typed and each time a question is answered. An edit made after the last check and before `R5o` still goes into the session's commit; step 5 documents it. An uncommitted `# User-review fix round` block that an interrupted session left in a tracked file is not in the run's record, so the check asks about it, as the old step 5 halted on it.

4. **Tests.**
   - `devscene-flow-host/tests/test_terminal_round_users_changes.py`: add a test, run in every checkout, for an edit made before the first call, while the screen's reviewer is out, and after a stop. Plant and commit an observations file, then have the user add a line holding `_MARK` to it. Assert that:
     - the run asks with `_TREE` naming `OBSERVATIONS`;
     - no commit adds the user's text and the file's bytes are unchanged while the question is open;
     - once the user commits the file and answers, the round reaches its committed plan, and the user's commit is the only one that adds the text.
   - `devscene-flow-host/tests/test_setup_functions.py`: with `observations_edited` returning `True` a modified observations file is named; with `False` it is not; the run reports record is left out in both. The existing cases, which pass nothing, stay as they are.
   - `devscene-flow-host/tests/test_setup_run.py`: with a tracked observations file holding a user's line, a headless `user_review` setup row still passes.

5. **`docs/cli.md`**, inside **A user-review round typed in a terminal.** only.

   Site A. Replace

   ```
   The task prompt is then committed alone, and the review file with the finished plan.
   ```

   with

   ```
   Files that are already committed are then committed again at once, apart from the plan. A review file that no commit holds yet is committed with the finished plan.
   ```

   Site B. Replace

   ```
   The run asks about any other file git tracks only when you type the command or answer a question.
   ```

   with

   ```
   The run asks about any other file git tracks, the improvement observations included, only when you type the command or answer a question. The flow-progress ledger and the run reports record are the exceptions, named below.
   ```

   Site C. Add these two items at the end of that bullet's list, after the item that opens "One made after a headless run was killed", with the same indentation:

   ```
     - One in the flow-progress ledger or in the run reports record `<stateDir>/run_summaries/<branch>_reports.json` goes into one of the run's commits, and the run does not ask about it. A new round replaces the ledger, and an edit of the old one that is not committed is lost.
     - One in the improvement observations, `<stateDir>/improvement_observations/<branch>.md`, goes into the session's commit at the ledger entry `R5o` when you make it after the run last checked for uncommitted changes, or when no commit holds the file yet. When that commit is refused, the session puts a file that was already committed back to the last commit, and your edit is lost.
   ```

**Deviations from plan:**
- The fix also changes the `check_tree` bullet of `devscene-flow-host/README.md`, which the plan does not name: it said the observations file is always left out, which is no longer true of a round typed in a terminal.
- `devscene-flow-host/tests/test_setup_functions.py` holds two cases beyond the plan's: an interrupted path still leaves out the user's edit, and `observations_edited` is called only when the file is modified, a `RecordError` it raises being `Failed("agent", …)`.
