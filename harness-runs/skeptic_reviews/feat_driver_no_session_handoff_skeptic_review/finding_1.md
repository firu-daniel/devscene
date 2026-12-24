### 1. A docs phase turned off after the survey is never found, so the run closes every open document and then cannot finish without documents

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (`NextDocsTarget._next`) — "docs_root = config.docs_root"; and the `next` node of `cli/templates/scripts/flows/task_docs_survey.graph.json` and `user_review_docs_survey.graph.json`
**Class:** Wrong behaviour
**Failure:** If the run driver resumes a task run stopped at `next` and `phases.docs` is now `false`, then it marks every open document skipped and ticks `Dd` without asking, and the completion check then refuses to finish the run while the phase stays off.

**Problem.** The task prompt requires: *"A docs phase found off while `Dd` or `R5d` is open, by the driver or by the docs survey's agent, parks the run with a question that says what the run recorded, what the configuration says now, and how to continue with the documents and without them. An answered park continues either way, and the run can then finish."*

Only `check` compares `phases.docs`, and only `check` and `survey` route to `switched_off`. `next` reads the same configuration, for `docs.root` alone. So once the target list is committed, nothing asks:

- **A resumed task run.** `run_single_row` continues a saved `Call` where it stopped, and a STOP or PAUSE during the survey or a document stops the walk at a function node. `next` then dispatches `docs-writer`, which by its own definition answers `phase_disabled`. That goes to `close`, which commits the target as `[-]`. The same happens to every other open target, then `Dd` is ticked `[x]`.
- **A resumed task run whose `docs` section was removed together with the phase.** `_next` raises "docs.root is not set" first, `run` turns that into `done`, and the graph goes on to `finish` and `tick`: `Dd` is ticked with every target still open.
- **A phase turned off while documents are being written**, on a task run or a round. The walk does not pass `check` again. A round's re-entry rule (`host/review_docs_run.py`) covers only a new launch.

The ledger still records `docs=true`, so `host/completion_check.py` → `check_completion` reports a disagreement and the run parks at its last step. There, `phases.docs` `false` can never pass. Setting it back to `true` finishes the run, but the documents stay unwritten, because `Dd` is resolved. Both ways on that the question promises are lost.

**Proof.** A probe over `tests/docs_drive_run.py` → `DocsDriveRun`, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`. Drive 1 surveyed two targets and stopped after the list's commit. `phases.docs` was then committed as `false` and drive 2 started, with the fake writer answering `phase_disabled`:

```
[docs-drive] D: docs target guide skipped: phases.docs is false
[docs-drive] D: docs target setup skipped: phases.docs is false
[docs-drive] D: docs phase: 0 written, 2 skipped, 0 open
[docs-drive] D: ledger entry Dd ticked: …
questions: []
completion passed: False | - phases.docs: recorded true, live false — gates Dd
```

Stopping after the first document's commit gave the same result for the second one. That a phase turned off within one drive ends the same way was confirmed by reading `_next` and the graph, not run. The probe's table has no run-complete row, so it called `check_completion` directly.

The fix's code and graph edge below were then applied in memory, with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe_no_root.py`. Resumed with `phases.docs` `false`, once with `docs.root` kept and once with the `docs` section removed, the run parked with one question and `Dd` `[ ]`. Answered with the phase still off, it handed off at `done` with `Dd` `[-]`, and `check_completion` passed, both times. The answer with the phase on was not run.

**Fix:** have `next` find the phase off and go to `switched_off`, which already asks and acts on the answer.

- [ ] In `docs_next_target.py`, import `PHASE_OFF_OUTCOME` from `devscene_flow_host.host.docs_phase_off` and add the constant `PHASE_OFF_LINE: Final = "D: the docs phase was found off before its next document"`.
- [ ] At the start of `_next`, replace

  ```python
        docs_root = config.docs_root
        if docs_root is None:
            raise RecordError("docs.root is not set")
  ```

  with

  ```python
        docs_root = config.docs_root
        phase_off = config.phases["docs"] is not True
        if docs_root is None:
            if phase_off:
                self._narrate(PHASE_OFF_LINE)
                return PHASE_OFF_OUTCOME
            raise RecordError("docs.root is not set")
  ```

  The phase is tested before the missing root, as `check` does (`host/docs_survey_step.py` → `_check`). A configuration that has a root goes on to the next sub-step's test.
- [ ] In `_next`, directly after the loop that returns `_cut_short`, replace

  ```python
        target = _first_open(section)
        if target is not None:
            carried = target.slug in taken_over_slugs(earlier, section, run=self._run)
  ```

  with

  ```python
        target = _first_open(section)
        if phase_off:
            if target is not None:
                carried = target.slug in taken_over_slugs(earlier, section, run=self._run)
                self._start(section.surveyed, target, docs_root, carried)
            self._narrate(PHASE_OFF_LINE)
            return PHASE_OFF_OUTCOME
        if target is not None:
            carried = target.slug in taken_over_slugs(earlier, section, run=self._run)
  ```

  With a `docs.root`, a finished document whose commit was cut short is still committed first, and `_start` puts back a half-written document and keeps the target open. Its return value is not used here. With no `docs.root`, `next` commits and puts back nothing, so a document an interrupted writer left modified stays modified when the question is asked.
- [ ] In the module docstring's *"The first of these that holds is the answer"*:
  - Add as the new step 1: no `docs.root` and a `phases.docs` that is not `True` is `PHASE_OFF_LINE` and `PHASE_OFF_OUTCOME`, before the list is read, with nothing committed or put back.
  - Directly after the step for an entry `[x]` on disk and not at `HEAD`, add as step 3: a `phases.docs` that is not `True` is `PHASE_OFF_LINE` and `PHASE_OFF_OUTCOME`, the first `[ ]` entry's document put back and its record `open`.
  - Renumber the other steps, so the old 1 to 5 become 2, 4, 5, 6 and 7, and the references to them: "the index added in 4 included" becomes "in 6", and "taken as in 3" becomes "as in 5".
- [ ] In the module docstring of `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py`, change "Finding the phase off: `host/docs_survey_step.py`'s and the survey agent's." to "Finding the phase off: `host/docs_survey_step.py`'s, `host/docs_next_target.py`'s and the survey agent's.", wrapped to the file's line length.
- [ ] In both graphs under `cli/templates/scripts/flows/`, add to the `next` node's `outcomes`: `"phase_off": { "to": "switched_off" }`. In both `description` texts, change "A docs phase that check or survey finds off parks at switched_off" to "A docs phase that check, survey or next finds off parks at switched_off". The two graphs must still differ only in `flow` and `description`. Copy both files unchanged over `scripts/flows/task_docs_survey.graph.json` and `scripts/flows/user_review_docs_survey.graph.json`.
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/review_docs_run.py`, the docstring says "Only `check` sees a docs phase switched off or a committed list that cannot be read; a walk continued past it would close every target, where the round must ask about the phase or tick the entry with its list unchanged." Replace that sentence with "Only `check` ticks the entry over a committed list that cannot be read, and it asks about a docs phase switched off before any later node runs." The re-entry rule itself stays.
- [ ] In `docs/watcher.md`, the `flows/user_review_docs_survey.graph.json` row, change "`switched_off` parks when `check` or `survey` finds the docs phase off" to "`switched_off` parks when `check`, `survey` or `next` finds the docs phase off".
- [ ] In `devscene-flow-host/README.md`:
  - Change "A docs phase found off, by `check` or by the survey's writer, parks at `switched_off`" to "A docs phase found off, by `check`, by `next` or by the survey's writer, parks at `switched_off`".
  - In **A user-review round's docs phase.** → **What an interrupted drive left.**, change "the walk starts again at `check`, which alone sees a docs phase switched off or a list that cannot be read" to "the walk starts again at `check`, which alone ticks `R5d` over a list that cannot be read, and asks about a docs phase switched off before any later node runs".
- [ ] In `docs/flow-graph-walker.md` → `### A run the driver starts ends on the driver`, the last bullet of "This supersedes, above:" (the one opening "the hand-off at `R5d`, in `### A user-review round's docs phase`") names the bullet **A call saved past `check` starts again at `check` while `R5d` is open in `HEAD`**, whose reason says "only `check` sees a docs phase switched off or a list that became unreadable between two launches". Add at the end of that last bullet: "The same reason's claim that only `check` sees a docs phase switched off is superseded too: `next` also finds it off, and parks at `switched_off` (`host/docs_next_target.py` → `PHASE_OFF_LINE`)." Leave the older bullet's own text as it is.

**Tests:**

- [ ] `devscene-flow-host/tests/test_docs_next_target.py`: the planted configuration has no `phases`, so add `"phases": {"docs": True}` to it. Add these cases:
  - With `phases.docs` `false` and with a value that is not a boolean: an open entry whose tracked document was left modified gives `Completed("phase_off")`, the document is back to `HEAD`'s bytes, the entry is still `[ ]` and the record's step is `open`; a list with no open entry gives `Completed("phase_off")`; an entry ticked on disk and not at `HEAD` still gives `save`.
  - With `phases.docs` `false` and no `docs` section: an open entry gives `Completed("phase_off")`, the entry is still `[ ]`, the one line narrated is `PHASE_OFF_LINE`'s text and no observation is added.
  - With `phases.docs` `true` and no `docs` section: `done`, with the line `D: the docs phase stopped: docs.root is not set`.
- [ ] `devscene-flow-host/tests/test_docs_survey_drive.py`: a drive over two targets is stopped with `on_commit("docs-targets", 1, "stop")`, then `clear_stop()` and `switch_docs(False)`. The next drive is `park`, starts no session, leaves `Dd` `[ ]` and the committed list unchanged, and its question equals `phase_off_question("task_docs_survey", "Dd", live="false")`. Answered with the phase off, the drive after it hands off with `Dd` `[-]`, `docs=false` recorded and no docs session. Answered with the phase on, it writes both documents, makes no second survey, and ticks `Dd`.

Run each of the two edited suites with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
