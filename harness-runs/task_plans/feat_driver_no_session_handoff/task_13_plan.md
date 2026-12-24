### Task 13 — Make `next: done` the driver command's only hand-off

**Goal:** The command cannot print any hand-off but `next: done`, on any engine, and every hand-off is preceded by the configured end-of-run checks.

**Depends on:** Task 12, after which `run_engine` returns `handed_off` only when every row is resolved, with `EngineOutcome.next_entry` always `NEXT_DONE`.

**The wire that stays.** Exit `0` still prints exactly two lines, `consumed:` with its indices and `next: done`. `cli/templates/scripts/autonomous-watcher.sh` parses them; it also still accepts a ledger id, and this branch does not change it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- the other suites that read `EngineOutcome.next_entry`, found by `git grep -l 'next_entry' -- devscene-flow-host/tests`

**Work:**

- [ ] `engine_run.py`: remove `EngineOutcome.next_entry`. `_hand_off` takes the narrator and the consumed indices, and narrates `hand-off: next done` as today. Keep `NEXT_DONE` as the one spelling of the word.
- [ ] `run_driver.py`: `answer` prints `next: done` for every `handed_off`, and `_drive` runs the end-of-run step for every `handed_off`. Remove the check for a missing entry.
- [ ] `run_driver.py`'s docstring: exit `0` is `next: done` on every engine; drop *"a hand-off at an entry runs no check, since an engine session finishes that run"*.
- [ ] Tests: replace `outcome.next_entry` assertions with the outcome's kind, and drop the field from planted outcomes. Keep one case per engine asserting the two stdout lines exactly.

**Verification:**

- Every suite this task edits passes, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`, and the whole-tree type check reports nothing in this package.
- `git grep -n 'next_entry' -- devscene-flow-host/src devscene-flow-host/tests` prints nothing.
