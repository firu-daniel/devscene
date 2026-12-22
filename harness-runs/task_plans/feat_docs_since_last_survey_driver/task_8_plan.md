### Task 8 — Prove failed and interrupted drives over such a list

**Goal:** Show, through whole drives with stubbed agents, that a failure leaves the earlier sections as they were and lets the run go on, and that a drive ended at any point loses no target, lists none as open twice, and lands the section and the moved targets once.

**Depends on:** Task 7, which adds to `devscene-flow-host/tests/docs_drive_run.py` the builders of a list with earlier sections, a target's moved form and the expected command pairs. The behaviour under test:

- This run's section and the takeover are one write of the list and one `docs-targets` commit. An earlier target taken over is `[-]` with the cause `moved to task` where it stood.
- A survey that fails on every attempt writes nothing. A refused list commit puts the list back to `HEAD`'s bytes. Either way `Dd` is ticked alone and the statistics run.
- After an interruption `HEAD`'s list is the only source for the earlier sections: a valid section of this run found on disk is rebuilt on top of it and committed without a second survey, and anything else uncommitted is put back and surveyed again.

This task changes no source file. A case that fails shows a defect in an earlier task: report it, do not bend the case.

### Targets

- `devscene-flow-host/tests/docs_drive_run.py` — a fresh checkout, and builders for the two undelivered sessions.
- `devscene-flow-host/tests/fake_planning_agent.py` — two optional entry keys.
- `devscene-flow-host/tests/test_docs_since_survey_resume_drive.py` (new)

**Work:**

- [ ] `docs_drive_run.py`: add `fresh_checkout()`, which leaves the run copy as a new checkout of its branch would be: tracked files at `HEAD`'s bytes, and every untracked and ignored file gone, the saved walk and the progress record included. In `fake_planning_agent.py`, add the entry keys `overloaded`, a result with `is_error` whose text holds one of `host/session_stream.py` → `OVERLOAD_MARKERS`, and `no_result`, a session that ends with no result event. Both read as `undelivered`; an entry without them behaves as before. Update both docstrings.
- [ ] New suite, failures: a survey refused on every attempt, and a refused list commit. Assert the committed and the on-disk list equal the planted one byte for byte, `Dd` ticked in a commit of its own, no question, and `("handed_off", "Do")`. No section of this run lands in these cases, so of the last bullet's helpers they call only `open_once`.
- [ ] New suite, interruptions: each of these, followed by a drive in the same run copy, one after `reset_copy()`, and one after `fresh_checkout()`:
  - a stop in the survey session, before the list's commit;
  - a kill right after the list's commit;
  - a stop between two documents;
  - a pause at a document's review;
  - an API overload and a session with no result, at the survey and at a document, repeated until the drive ends.
- [ ] New suite, an engine session's edit cut short on disk: the target added to this run's section and not yet marked in the earlier one, and marked in the earlier one with no section of this run.
- [ ] Two helpers in the new suite:
  - `open_once`, called at the end of every case, the failures included: no slug is `[ ]` in two sections, in any committed version of the list.
  - `landed_once`, called only in the interruption and cut-short-edit cases, after the drive that lands the section: exactly one commit in the history adds this run's section, and the same commit marks the earlier targets; every target planted open is in this run's section once.

**Verification:**

- `tests/test_docs_since_survey_resume_drive.py` passes.
- In the diff, every name `docs_drive_run.py` already had keeps its signature and behaviour, and a `fake_planning_agent.py` entry without `overloaded` or `no_result` behaves as before, since other suites use both modules.
- The new file opens with *"The rule this file exists to enforce"* and lists what it leaves out.
- No case asserts a duration.
