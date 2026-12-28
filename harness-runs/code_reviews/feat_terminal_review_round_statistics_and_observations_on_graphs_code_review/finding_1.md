### 1. Commit a typed round's observations after both refusals at `R5o`

**File:** `devscene-flow-host/src/devscene_flow_host/host/terminal_observations.py` (`end_call`) — "await observations.finish()"; and `devscene-flow-host/src/devscene_flow_host/host/observations.py` (`Observations.finish`) — "if target.users_checkout and self._is_edited(rounds):"
**Class:** Wrong behaviour
**Failure:** If the user answers the question about the refused tick of `R5o`, on a branch whose `HEAD` holds no observations file and whose observations commit was refused in the same call, then `Observations.finish` takes the run's own block for a change of the user's, and the round is handed over with its observations in no commit.

**Problem.** The sequence, all in a round typed in a terminal:

1. The commit of the observations is refused. `HEAD` holds no observations file, so `put_back` leaves the file on disk, with the round's block under `# User-review fix round <n>`.
2. The tick of `R5o` is refused too, so the call ends with a question. One cause that refuses the first commit usually refuses the second.
3. The user fixes the cause and answers. A new process ticks `R5o`, and `end_call` calls `finish`.
4. That process holds no entry under the round's label, so `rounds` in `finish` is empty. `_is_edited` finds a label it does not know, `finish` logs `EDITED_LINE` and commits nothing.

A headless round commits its observations in the same case. The task prompt asks that the user's answer has *"the effect it has in a headless round"*.

A probe over `RoundPlanningRun` with both commits refused once and no file at `HEAD` showed it. The typed round ended at `R5c` with the file untracked and the note *"has a change this run did not make; its observations are not committed"*. The headless round had the file at `HEAD`. With the round's derived label and entries known to `_is_edited`, the typed round committed the file too, without the round's block, as the headless one does.

Task 11 recorded this as *"A defect found and not fixed"*. Task 2 fixed only the refusal and the `finish` of one same call.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py`, add one function that both callers below use:

   ```python
   def round_closing_block(
       repo_root: Path, state_dir: str, branch: str, number: int
   ) -> tuple[str, tuple[tuple[str, str, str, str], ...]] | None:
       """The round's label and its entries as `Observations.users_edit` takes them; `None` when one
       condition could not be derived."""
   ```

   Move the body of `closing_files.py` → `_is_runs_observations` that derives the label and the entries into it: the `not_derived` list, the `except Exception`, and the tuple of `(category, problem, evidence, cost)`. `_is_runs_observations` then returns `False` for `None`, and `not observations.users_edit(*block)` otherwise. Its behaviour does not change.
2. Give `Observations.finish` the two parameters `users_edit` has, `label: str | None = None` and `entries: Sequence[tuple[str, str, str, str]] = ()`. Where `label` is given, put `label: [_block(*entry) for entry in entries]` into `rounds` before the held entries are collected, and let a label the drive holds itself replace it, so that no entry is counted twice.
3. In `end_call`, once the step has landed on `USER_REVIEW_ENGINE`, take the round from the ledger header at `HEAD` (`_committed_header`), call `round_closing_block` for it in `asyncio.to_thread`, and hand its label and entries to `finish`. With `None`, with no round number, or on `task`, call `finish()` as today. An error there must not leave `end_call`: treat it as `None`.
4. Change the texts that state the old behaviour:
   - the rule on `finish` in the docstring of `host/observations.py`, and the rule on a landed step in that of `host/terminal_observations.py`;
   - in `docs/cli.md`, under *"During the statistics and the observations, no copy is kept"*, delete the item that opens *"One case is the other way round. When no commit holds the observations file yet, and both its commit and the commit of its tick were refused"*;
   - in the docstring of `devscene-flow-host/tests/test_terminal_review_closing_agreement.py`, delete the *"Deliberately not covered"* item that opens *"A refused commit and a refused tick of `R5o` on a branch whose `HEAD` has no observations file."*

**Tests.** In `devscene-flow-host/tests/test_terminal_review_closing_agreement.py`, add a case to `test_a_refused_tick` that refuses the same two commits of `R5o` without planting an observations file. Both routes must end with the file at `HEAD`, no block under the round's label and nothing uncommitted. In `devscene-flow-host/tests/test_terminal_observations.py`, add the case that a line of the user's in that untracked file still makes `finish` commit nothing.
