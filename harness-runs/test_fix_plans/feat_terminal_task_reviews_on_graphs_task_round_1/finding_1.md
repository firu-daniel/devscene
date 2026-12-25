### 1. Make the headless cut wait for the ended sessions' rows

**Site:** `devscene-flow-host/tests/task_planning_run.py` → `_CUT` (its `def ready():`) and `TaskPlanningRun._plant_cut`, which fills it

**Failing test:** `devscene-flow-host/tests/test_terminal_task_interruptions.py` — `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session[task-plan-reviewer-1-wrote]`

**Class:** Wrong behaviour

**Failure:** If the test gate runs `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session[task-plan-reviewer-1-wrote]`, then it can fail with `AssertionError`, `Left contains 1 more item: {'state/improvement_observations/.replace.nar9916g': ''}`.

**Quoted from the log:**

```
tests/test_terminal_task_interruptions.py:422: 
tests/test_terminal_task_interruptions.py:292: in _goes_on
>       assert outcome.files == {**_FILES, **(more_files or {})}
E       AssertionError: assert {'state/archi... PASS\n', ...} == {'state/task_...ion 1\n', ...}
E         
E         Omitting 14 identical items, use -vv to show
E         Left contains 1 more item:
E         {'state/improvement_observations/.replace.nar9916g': ''}
tests/test_terminal_task_interruptions.py:265: AssertionError
FAILED tests/test_terminal_task_interruptions.py::test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session[task-plan-reviewer-1-wrote]
=========== 1 failed, 7575 passed, 2 warnings in 1443.61s (0:24:03) ============
```

**Diagnosis** (new this round; first round, no earlier log): a race in the test-support module. The kill lands inside a file write instead of while the driver waits for the agent.

- The leftover is the temporary file of `devscene-flow-host/src/devscene_flow_host/records/atomic_file.py` → `replace_file`. It is empty, so the driver died between `tempfile.mkstemp` and the end of the write. `SIGKILL` cannot be caught, so the `except BaseException` cleanup did not run.
- In this case the parity and architecture reviewers answer, and the plan reviewer, started with them, is the cut. `ready()` lets the cut kill the driver once `calls.jsonl` holds the answered sessions' lines.
- `devscene-flow-host/tests/fake_planning_agent.py` writes that line before its process exits. Only after the exit does the driver call `Observations.session_ended`, which rewrites `state/improvement_observations/feat_x.md` through `replace_file`. The kill can therefore land during that rewrite.
- Session starts do not race: `ClaudeExecutor.run` opens a session's row, and so finishes that write, before it launches the process whose argv `ready()` waits for.
- The suite's header lists "A kill inside a call anywhere but at a commit of a round or a plan" as not covered, so this case is not meant to hit a write.

**Fix:** make `ready()` also wait until the observations file shows a finished row for each answered session. A row visible there means its `os.replace` is done.

In `_CUT`, add this function before `ready()`:

```python
    "def ended():\n"
    "    tables = [line for line in lines({observations!r}) if line.startswith({table!r})]\n"
    "    rows = tables[-1].removeprefix({table!r}).split('; ') if tables else []\n"
    "    done = [row for row in rows if not row.endswith(' running')]\n"
    "    return [row for row in done if row.split()[2] != {screen_row!r}]\n"
```

and replace the `return` of `ready()` with:

```python
    "    answered = len(lines({calls!r})) >= {answered} and len(ended()) >= {answered}\n"
    "    return len(started) >= {started} and answered\n"
```

- [ ] Add a module-level `Final` beside `_CUT` for the table's opening: `_SESSIONS_TABLE: Final = "- **evidence:** seq node agent attempt result duration cost: "`.
- [ ] In `_plant_cut`, pass three more arguments to `_CUT.format`: `observations=str(self.copy / OBSERVATIONS)`, `table=_SESSIONS_TABLE` and `screen_row=SCREEN_REVIEWER.partition(":")[2]`. A row names its agent without the `devscene:` prefix.
- [ ] Keep the last matching line, as written above: the running drive's table is the last one in the file, after any earlier drive's.
- [ ] Update the comment above `_CUT` to say it also waits until the driver has written the row of each session that answered.
- [ ] Change no assertion in `test_terminal_task_interruptions.py`, and do not filter `.replace.*` out of `outcome_of`: that would hide a real leftover.
- [ ] Apply the fix even if the named test passes before it: the race depends on timing, so one pass does not disprove it.

**Deviations from plan:**

- The named test passed before any edit (116 passed in its file). The implementer's row-`G.4` check closes a unit as already passing on such a pass; this unit was implemented instead, because the last step above requires it and no earlier commit had changed the fix site.
- The race was not reproduced, so no failing run was turned into a passing one. That the fix removes it rests on reading the code: `host/observations.py` → `_changed` saves the record and then replaces the observations file, so a row visible in that file means both writes are done. The file's 116 tests also pass after the fix.
