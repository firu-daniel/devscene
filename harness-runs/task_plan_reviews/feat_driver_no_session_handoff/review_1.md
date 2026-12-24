# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **The docs park's answer is archived before the function that reads it has run** — `task_10_plan.md`, with the producer's half in `task_9_plan.md`
   `settle_docs_phase_off` is the first function of a `run_single_row` row that reads its park's answer. Every other one only re-runs, so losing the pair costs it nothing. `host/single_row.py` → `run_single_row` returns `consumed` as every pair of the graph "whenever a walk ran", whatever the exit. `continue_run` first records `answered`, which saves the `Call` at `switched_off`, and only then does `clear_set` ask for STOP and PAUSE. So a drive that resumes on the answer and halts there returns `stopped: pause` (or `stop`) with that pair in `consumed`. The watcher archives it (`autonomous-watcher.sh` → `archive_driver_consumed`). The window is real: the setup row screens the new answer with an agent session before the docs row is reached.
   On the next drive the pair is no longer among the answered pairs. A task run continues at `switched_off`; a round starts again at `check`. By Task 9's rule, "anything else is `phase_off`", so the same question is asked again. On a task run this happens even when the person has already set `phases.docs` to `true`. Neither task mentions `consumed`, and Task 10 has the row return `run_single_row`'s outcome as it is.
   This repeats a lesson in `harness-runs/lessons.md` → `## Unattended control loops`: "An answered park is archived only once the unit it rules on has landed: a park or a pause that re-runs that unit leaves the answer where the re-run reads it."
   **Raised against:** "drop `_entry_open` and the `next_entry` it set, so the row returns `run_single_row`'s outcome."
   **Must hold:** A pair raised by `<flow> switched_off` is reported as consumed only by a drive in which `settle_docs_phase_off` acted on it. A drive that halts before that leaves the pair where the next drive reads it, for `Dd` and for `R5d`.
   **Class:** Broken contract
   **Failure:** If the run driver resumes an answered docs park and halts on PAUSE or STOP before the call at `switched_off`, then the watcher archives the answer and the next drive parks with the same question again instead of continuing.
   **Fix:** In `task_9_plan.md`, have `DocsPhaseOff` expose which answered pair it used in this drive, and state that contract. In `task_10_plan.md`, have `run_docs_row` leave an answered `switched_off` pair out of the outcome's `consumed` unless the function used it, and restate the contract there. Add cases for a task run and a round: the park is answered, PAUSE stops the drive before the call, `consumed` does not name the pair, and the next drive acts on the answer with no second question. Cover the answer with the phase on and with it off. Task 10 is already at 20 points and 5 bullets, so put this in its existing `docs_survey_run.py` and cases bullets, or split the task.

## Should Fix
- `task_10_plan.md` — the module docstring of `test_user_review_docs_drive.py` says the round answers `next: done`, never `next: R5d`. No bullet asks for that line to change, but Task 11's check that `git grep -nE 'next: (R5d|Dd)\b'` prints nothing matches it, in a file Task 11 does not target. Name the docstring in Task 10, or let Task 11's check allow it as Task 13's does.
- `task_17_plan.md` — "The run summary says the list could not be read" is not true in every unreadable case. `check` also answers `unreadable` when only an earlier run's section is malformed, while the summary parses this run's section alone. Say that the documents are not reported as written, or limit the sentence to a list whose own section cannot be read.

## Nice to Have
- `task_12_plan.md` — in the verification grep, `next Do$` cannot match a leftover in `docs_drive_run.py`, because that source line ends in `",`. Use `next Do"`.
- `task_13_plan.md` — the last target, "the suites that build a `RunGatesOutcome` or `RowOutcome` with a third argument", could name them: `test_run_gates_drive.py`, `test_run_gates_run.py`, `test_review_gates_run.py`, `test_review_docs_run.py` and `test_docs_survey_run.py`.
