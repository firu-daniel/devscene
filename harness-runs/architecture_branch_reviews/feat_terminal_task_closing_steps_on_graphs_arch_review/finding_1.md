### 1. Two names that one module alone uses are in the shared `branch_artifacts.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` → `RUN_LOGS_DIRECTORY` (`RUN_LOGS_DIRECTORY: Final = "autonomous_logs"`) and `SESSION_OBSERVATIONS` (`"/session_observations/{branch}.md"`)

**Grade:** Should Fix

**Problem.** The branch adds two constants to the shared owner module, and each has one user in the source:

- `RUN_LOGS_DIRECTORY` is imported only by `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` (`_Call._observations_target`).
- `SESSION_OBSERVATIONS` is imported only by `devscene-flow-host/src/devscene_flow_host/records/session_notes.py` (`session_notes_path`). `host/observations_step.py` reaches the file through `session_notes_path`, not through the constant.

`devscene-run-report` and the tests import neither.

**Rule.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a run-artifact name *"that more than one module uses is owned by"* `records/branch_artifacts.py`, and *"a name one module alone uses stays in that module"*. The same section and the **A record reader** row of `## What accompanies a new unit here` put a reader's `Final` name constants in the reader's own module. `branch_artifacts.py` says the same of itself under *"Deliberately not covered"*: *"A name read or written by one module alone, which stays in that module"*.

It is not a Must Fix: both paths resolve correctly, so no run gives a wrong result.

**Fix.**

- [ ] In `records/session_notes.py`, define `SESSION_OBSERVATIONS: Final` with its present value, importing `SCRATCH_DIRECTORY` from `records/branch_artifacts.py` in place of `SESSION_OBSERVATIONS`. Change the docstring's opening, which now cites `records/branch_artifacts.py` → `SESSION_OBSERVATIONS`, to name the module's own constant, and say there that the session of a task run typed in a terminal writes the file.
- [ ] In `commands/terminal_run.py`, define `RUN_LOGS_DIRECTORY: Final = "autonomous_logs"` beside the module's other constants and drop it from the `records.branch_artifacts` import. Carry over the statement that it is the directory name `cli/templates/scripts/autonomous-watcher.sh` → `LOGS_DIR` uses under the main checkout's state directory.
- [ ] In `records/branch_artifacts.py`, delete both constants and the docstring sentences that open "`SESSION_OBSERVATIONS` lies in it" and "`RUN_LOGS_DIRECTORY` is a directory name". Keep `SCRATCH_DIRECTORY` and its sentence.
- [ ] Update the two documents that name the constant's home as `records/branch_artifacts.py`, so that they name `records/session_notes.py`: `devscene-flow-host/README.md`, the bullet **The interactive tests.**, and `docs/instruction-files.md`, the bullet **The path** under **The session's notes of the interactive tests have two owners.**

No value changes, so no behaviour or test expectation changes.
