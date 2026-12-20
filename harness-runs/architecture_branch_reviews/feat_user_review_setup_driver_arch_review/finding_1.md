### 1. Import the engine ids from their owner

**Sites**

- `devscene-flow-host/src/devscene_flow_host/host/screen_record.py` → `SCREEN_ENTRIES`, the keys `"task": (` and `"user_review": (`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → `SetupFunctions.__init__`, `engine: str = "task",`
- `devscene-flow-host/src/devscene_flow_host/host/completion_check.py` → `CHECKED_ENGINE: Final = "task"`

**Problem**

This branch makes `devscene-flow-host/src/devscene_flow_host/records/ledger.py` the owner of the two engine ids, as `TASK_ENGINE` and `USER_REVIEW_ENGINE`, and moves `host/phases.py`, `host/ledger_creation.py`, `host/run_exits.py` and `commands/run_driver.py` onto them. The three sites above still spell the same ids as string literals. `render_ledger` now indexes `SCREEN_ENTRIES[engine]` with an id from the constants, so the two spellings meet in one lookup, and `setup_functions.py` already imports `USER_REVIEW_ENGINE` beside its literal `"task"`.

**Rule:** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's in-record literals are module-level `Final` constants in the module that reads or writes them, "and other modules import them from there".

**Why Should Fix:** the values agree today, so no run gives a wrong result.

**Fix**

- [ ] In `host/screen_record.py`, import `TASK_ENGINE` and `USER_REVIEW_ENGINE` from `devscene_flow_host.records.ledger` and use them as the keys of `SCREEN_ENTRIES`.
- [ ] In `host/setup_functions.py`, add `TASK_ENGINE` to the existing `records.ledger` import and write the default as `engine: str = TASK_ENGINE`.
- [ ] In `host/completion_check.py`, import `TASK_ENGINE` and write `CHECKED_ENGINE: Final = TASK_ENGINE`.

Leave `"task"` where it is not an engine id: the commit unit kinds in `host/commit_points.py`, `host/entry_loop.py` and `host/loop_rows.py`, and `TASK_GATE_KEY` in `records/test_fix_plans.py`. Expected values in the tests stay literals. No behaviour changes, so no new test is owed.
