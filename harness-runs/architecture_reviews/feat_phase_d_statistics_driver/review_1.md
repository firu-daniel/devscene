# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` / `task_11_plan.md` — the lazy executor has no shared home.** Task 11 says *"Build the executor at the first dispatch, so a resumed commit reads no plugin file"*, which is what `host/run_gates_run.py` → `_FirstDispatchExecutor` does today. Task 9 moves four names into `host/row_walk.py` and this class is not among them, so Task 11 is likely to write a second copy or import a private name. Rule source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"Before adding a copy of anything, grep for it."*). Moving the class as a fifth name, with its case in `test_row_walk.py`, would settle it. Not a Must Fix: the plan forces neither outcome, and behaviour is the same.
2. **`task_10_plan.md` — the ref-lock retry would be a second copy.** It is described as done *"as `host/graph_change.py` → `_record` does"*. One shared helper for a commit retried on `CommitRefLockError` would keep the attempt bound and the backoff in one place. Same rule source as item 1.
3. **`task_9_plan.md`, `task_10_plan.md`, `task_11_plan.md`, `task_12_plan.md` — docstrings and test headers are named unevenly.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires a module docstring stating its rule and what it leaves out, and a header on each new test file. Task 9 names the docstring but not the header of `test_row_walk.py`; Tasks 10 and 11 name neither; Task 12 names its header. Task 15 relies on the docstrings. Not a Must Fix: the implementer reads that conventions document before starting.

## Nice to Have
1. **`task_10_plan.md` — the statistics path.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` wants a record's fixed directory and file names as module-level `Final` constants in the module that reads or writes them. The task gives the path inline and does not say so.
