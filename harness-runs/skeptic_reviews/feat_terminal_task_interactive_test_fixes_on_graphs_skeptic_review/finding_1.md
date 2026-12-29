### 1. A round's list that is gone from disk ends every call with exit 2 instead of a question

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py` (`decide_loop_entry`) — "if generator is None and row.ledger_entry is None and index.exists():"
**Class:** Wrong behaviour
**Failure:** If a user deletes the last failed round's list or its folder while a finding is open and types `/devscene:branch-start-plan-autonomous`, then `flow-walker.sh run` exits 2 with `the readiness index '<list>' does not exist`, each time it is typed, instead of asking.

The task prompt requires that "a list that cannot be read" is "asked about in the terminal" and that "the answer continues the run". `docs/cli.md` repeats it: "The list of a failed round of the interactive tests cannot be read … Put the list right and commit it, then answer."

**Why it is reachable:**

- `read_test_round` (`records/ui_test_rounds.py`) reads the rounds from `HEAD`, where the list is there with open findings. So the interactive-tests row ends with `fix`, and `_run_table` runs the row of the fixes.
- `decide_loop_entry` reads the list on disk. An unreadable one is sent to `pick`, which asks. The `index.exists()` condition leaves out an absent one, so its `RecordError` propagates through `run_entry_loop` and `run_engine` to the command, which exits 2.
- Nothing puts the file back: `reopen_index_ticks` leaves a file that is not on disk alone.

**Proof, by a probe** (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, over the helpers of `tests/test_terminal_tests_users_changes.py`): the run was stopped at the first implementer's hand-out, the list was changed and the command typed twice.

- The list overwritten with other text: `action: ask`, both times.
- The list deleted: `flow-walker: the readiness index '…/feat_x_qa_review/qa_review_0.md' does not exist`, both times.
- The whole round folder deleted: the same fault, both times.

A second probe applied steps 1 and 2 below in memory: the run asked, and with the file put back and the question answered it fixed both findings, ran round 2 and ended `done`.

**Fix:**

1. In `loop_entry.py` → `decide_loop_entry`, drop the `index` variable and the `index.exists()` condition:

   ```python
   except RecordError:
       if generator is None and row.ledger_entry is None:
           return StartLoop(PICK_NODE)
       raise
   ```

   In the module docstring, change "an index on disk that `read_readiness` cannot read, on a row with no `generator`" to "an index that `read_readiness` cannot read, an absent one included, on a row with no `generator`", and change "an absent index is the readiness `RecordError`, whatever the ledger marks" to "an absent index is the readiness `RecordError`, whatever the ledger marks, but for the next case".

2. In `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`, add beside `INDEX_CHANGED_CAUSE`:

   ```python
   INDEX_GONE_CAUSE: Final = (
       "{index} is gone from disk. Put it back as the last commit holds it, then answer."
   )
   ```

   In `GuardedLoopFunctions._before_pick`, directly before `reopen_index_ticks(root, self._index)`:

   ```python
   if not (root / self._index).exists():
       return INDEX_GONE_CAUSE.format(index=self._index)
   ```

   `INDEX_CHANGED_CAUSE` does not fit here: it says "Commit it", and a committed deletion would take the failed round out of the count. In the module docstring, extend "any other change of the row's index refuses" with ", its absence included".

3. In `devscene-flow-host/tests/test_loop_entry.py`, replace `test_an_absent_index_is_a_record_error_on_a_row_owning_no_ledger_entry` with a case that expects `StartLoop("pick")` for the same plant, and name it `test_an_absent_index_starts_at_pick_on_a_row_owning_no_ledger_entry`. In the file's docstring, the sentence on an index that cannot be read becomes: "An index that cannot be read, an absent one included, starts at `pick` on a row with no generator and no ledger entry, and is a `RecordError` on a row that owns one."

4. In `devscene-flow-host/tests/test_terminal_tests_users_changes.py`, add after `test_a_rounds_list_ticked_whole_and_edited_is_asked_about`:

   ```python
   def test_a_rounds_list_gone_from_disk_is_asked_about(
       tmp_path: Path, monkeypatch: pytest.MonkeyPatch
   ) -> None:
       run = _planted(tmp_path, monkeypatch, main_checkout=False)
       with run.with_ui_tests(["It opens"]):
           _to_the_fixes(run, _FAILS_TWICE)
           (run.copy / _MERGED).unlink()

           action = drive_session(run, "task", _testers())
           assert (
               f"{_MERGED} is gone from disk. Put it back as the last commit holds it, then answer."
           ) in _question(action, "question_1.md")

           git(run.copy, "checkout", "--", _MERGED)
           passes = _testers(_passes(1, round_number=2))
           fixes = [{_PAGE: "fix 1\n"}, {_PAGE: "fix 2\n"}]
           _assert_done(drive_session(run, "task", passes, replies=["Done.\n"], fixes=fixes))

       assert _implementers(run) == 2
   ```

   In that file's docstring, extend the item that opens "an edit in the round's list" with: "A list gone from disk is asked about as well."

5. In `devscene-flow-host/README.md`, the item **A list that cannot be read** says that the interactive-tests row asks, at `resolve`. That holds only for a list `HEAD` holds in an unreadable form. Add: "When only the copy on disk is unreadable or gone, the fixes' row asks, at `pick`."

The implementers in step 4 are counted from `run.started`; the one `_to_the_fixes` hands out never starts, so two are expected.
