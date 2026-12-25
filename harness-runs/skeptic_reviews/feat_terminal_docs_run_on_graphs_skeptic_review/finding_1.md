### 1. A terminal run that takes over a headless end-of-run park commits or discards the user's own edits

**File:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` (`_EndOfRunStep.run`) — "if await asyncio.to_thread(self._record.read) is not None:"
**Class:** Wrong behaviour
**Failure:** If a headless docs catalog run parks at an end-of-run check, and the user edits files in that checkout and then types `/devscene:branch-start-docs-autonomous`, then `run_end_of_run_step` commits every uncommitted edit made since the park as `chore: Apply end-of-run fixes for <branch>`, and puts an edited file under `.github/workflows/` back to `HEAD`.

The task prompt requires: "A change of the user's that the run did not make is neither discarded nor committed", and that a session can go on "when a headless run did the first part".

The module docstring rests on this claim: "A record found at the start is a fix cut short, by either route, and is finished as above." It does not hold. A headless step also leaves a record when it parks normally: `_finish` ends with `if recorded and not users_checkout: await asyncio.to_thread(self._write_record)`, after its fixes were committed and its question was written. Everything that differs from that record later is an edit a person made. The terminal step cannot tell this record from one of a fix cut short, so `_owed` returns the user's edits: `_put_workflows_back` restores the workflow files and `_commit` commits the rest.

It is reachable by the ordinary route: a configured check still fails after its fix, the watcher's run parks, and the user goes on in a terminal in the same run copy. `run` asks the open question, the user replies, and the step runs with the headless record in place.

**Proof.** A probe over `run_end_of_run_step`, with the `_Run` fixture of `devscene-flow-host/tests/test_end_of_run_step.py`, was run by `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`. Each case parked with `users_checkout=False`, edited files, answered, and ran again with `users_checkout=True`:

- `a.md` corrected and an unrelated `notes.txt` edited: the step passed, one fix commit held `['a.md', 'notes.txt']`, and nothing was left uncommitted;
- a workflow file corrected: the step parked again, and the file was back at its old bytes, `'bad\n'`. The user's text was gone.

The suite has the terminal-only case (`test_the_users_correction_after_a_park_is_not_committed`) and the headless-only one (`test_a_persons_uncommitted_edit_after_a_park_is_committed_on_resume`), but not the takeover.

**Fix:** mark the record a headless park leaves, and have a step in the user's checkout drop it.

1. `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py`:
   - Add a last field `parked: bool = False` to `RecordedTree`. Add to its docstring: "`parked` is true when the step wrote it after its question, with nothing of a fix left to commit."
   - `EndOfRunRecord.write` also writes `"parked": tree.parked`.
   - `_decode` passes `parked=document.get("parked") is True`, so a record without the key reads as `False`. Keep `_VERSION` at `1`.
2. `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`:
   - `_write_record` writes `replace(self._tree(), parked=True)` (`dataclasses.replace`).
   - `_settle_committed` keeps the flag: write `RecordedTree(now.head, {**recorded.changes, **kept}, parked=recorded.parked)`.
   - `run`: replace the block that begins `if await asyncio.to_thread(self._record.read) is not None:` with:

     ```python
     recorded = await asyncio.to_thread(self._record.read)
     if recorded is not None and recorded.parked and self._request.users_checkout:
         # Nothing of a fix was owed at that question: every later change is the user's.
         await asyncio.to_thread(self._clear_record)
     elif recorded is not None:
         await asyncio.to_thread(self._settle_committed)
         await self._put_workflows_back()
     ```
   - `_record_once`: when a record exists and is `parked`, write it again with `parked=False` and the same `head` and `changes`, before the fix starts. A headless fix killed after that is then still a fix cut short. This changes nothing a headless run commits.
   - Module docstring, under "With `users_checkout` set": replace "A record found at the start is a fix cut short, by either route, and is finished as above." with "A record a headless step left at its question is cleared at the start, since every change after it is the user's. Any other record is a fix cut short, by either route, and is finished as above."

**Tests**, in `devscene-flow-host/tests/`:

- `test_end_of_run_step.py`, new cases that park with `step()` and go on with `step(users_checkout=True)`:
  - a corrected file and an unrelated edited one: the outcome is `EndOfRunOutcome("passed", (1,))`, there is no fix commit, both files are still uncommitted with the user's bytes, and there is no record;
  - an edited workflow file that makes the check pass: the outcome is passed, and the user's bytes are still on disk;
  - a fix cut short in a headless step that resumed from its park, planted as a record with `parked=False` and a changed file: the terminal step commits that file.
- `test_end_of_run_step.py`, `test_a_check_still_failing_parks_with_its_partial_fix_committed`: the expected record becomes `RecordedTree(run.head(), {}, parked=True)`. Every other headless case keeps its expected values.
- `test_end_of_run_record.py`: a record with `parked=True` reads back, and a document without the key reads as `parked=False`.

**Deviations from plan:**

- The case of a headless fix cut short after a park does not plant its record. It parks headless, answers, and kills the resumed headless step at its commit, so `_record_once`'s rewrite to `parked=False` is tested too. It shares `_killed_at_its_commit` with the existing cut-short case.
- The step's docstring entry on an edit made while a record exists now says "a record of a fix cut short", since a parked record no longer claims such an edit.
- `devscene-flow-host/README.md`'s entry on the record also names when a step in the user's checkout clears it.
