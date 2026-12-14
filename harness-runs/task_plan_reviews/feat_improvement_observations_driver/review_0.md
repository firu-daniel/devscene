# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_8_plan.md` — the new section heading breaks a suite the task does not edit**
   Task 8 changes the file's section heading to `# Run driver — <now>` while `flush` keeps working as `bind` then `finish`, so the real command writes the new heading from this task's commit on. `devscene-flow-host/tests/test_run_driver_control.py` → `test_an_infrastructure_failure_is_re_dispatched_alone_and_observed` runs that command and asserts `"\n# Script-driven planning — " in "\n" + text`. The suite is not in Task 8's `### Targets`. Tasks 10 and 11 edit that file later, but neither names this assertion: Task 10 covers "the two headings it looks up" and Task 11 the session table.
   **Raised against:** "holding `# Run driver — <now, UTC>` and the closing label `# Task run (Phase D)`"
   **Must hold:** Every existing assertion on the old section heading `# Script-driven planning — ` is updated by the task that changes the heading, and the file holding it is in that task's `### Targets`.
   **Class:** Wrong build
   **Failure:** If the implementer builds Task 8 as written, then `test_an_infrastructure_failure_is_re_dispatched_alone_and_observed` in `tests/test_run_driver_control.py` fails on its `# Script-driven planning — ` assertion, in a file the task never mentions.
   **Fix:** In `task_8_plan.md`, add `devscene-flow-host/tests/test_run_driver_control.py` to `### Targets`, and add to an existing Work bullet that the section-heading assertion in that test follows the new heading. Keep the task at five Work bullets.

2. **`task_12_plan.md` — `note_restore` as specified records a later row's restore as redone work**
   The task states that only the first restore of a drive counts, because a later row's restore follows work this same drive did. The Work bullets build something else: `prepare_drive` calls `note_restore` only when the restore changed something, "and not at all when it did not", and `note_restore` "does nothing after its first call in a drive". When the drive's first restore changes nothing, no call is made, so a later row's changed restore is the first call and makes the entry. `prepare_drive` runs once per planning row, per loop row and for the Run gates fix loop (`host/planning_run.py`, `host/loop_run.py`, `host/run_gates_run.py`), so one drive reaches this. The listed tests do not cover an unchanged restore followed by a changed one.
   **Raised against:** "`prepare_drive` calls `note_restore` with the script's line when the restore changed something, and not at all when it did not."
   **Must hold:** Only the first restore a drive runs can contribute to `Work was redone after a resume`, whether or not that first restore changed anything, and a test holds the case of an unchanged first restore followed by a changed one.
   **Class:** Wrong build
   **Failure:** If the implementer builds the two `note_restore` bullets as written, then a drive whose first restore prints `restored: none` and whose later row's restore prints `restored: 0 tracked, 1 untracked` writes a `Work was redone after a resume` entry although nothing was resumed, against the prompt's "none when it does not".
   **Fix:** In `task_12_plan.md`, have `Observations` learn of the drive's first restore whatever its result (for example, `prepare_drive` reports every restore with whether it changed anything, and only the first report can make or extend the entry). Add the test case: first restore unchanged, second changed, no entry.

3. **`task_17_plan.md` — the Verification asks for a run of a suite the task does not edit**
   `tests/test_statistics_step.py` is not in the task's `### Targets`, and the task says it is not edited. `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids a Verification bullet naming a test file the unit neither creates nor edits.
   **Raised against:** "`tests/test_observations_step.py` passes, and so does `tests/test_statistics_step.py`, unedited."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet asks for the result of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs `tests/test_statistics_step.py`, a run the test-run rule forbids for this unit.
   **Fix:** In `task_17_plan.md`, reduce the bullet to `tests/test_observations_step.py` passing. State the no-change requirement as something read off the diff: `host/statistics_step.py`'s log lines and observation texts are unchanged.

4. **`task_18_plan.md` — the Verification asks for a run of two suites the task does not edit**
   `tests/test_statistics_run.py` and `tests/test_statistics_drive.py` are not in the task's `### Targets`. The same rule applies as in finding 3.
   **Raised against:** "`tests/test_single_row.py` passes, and `tests/test_statistics_run.py` and `tests/test_statistics_drive.py` pass unedited."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet asks for the result of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs `tests/test_statistics_run.py` and `tests/test_statistics_drive.py`, runs the test-run rule forbids for this unit.
   **Fix:** In `task_18_plan.md`, reduce the bullet to `tests/test_single_row.py` passing. Keep the no-behaviour-change requirement as a check on the diff, for example that `StatisticsRequest` and `StatisticsOutcome` stay importable from `host/statistics_run.py` with the same fields.

## Should Fix
- **`task_7_plan.md` — "after a delimiter" is not defined for `scrub_absolute_paths`.** The constant that moves with the module, `_DELIMITERS`, lists the characters that may *follow* a needle: it has `)` but neither `(` nor `=`. An implementer who reuses it leaves `(/private/tmp/x)` and `path=/private/tmp/x` unscrubbed. Name the opening characters the rule accepts, and add a case for `(` and `=`.
