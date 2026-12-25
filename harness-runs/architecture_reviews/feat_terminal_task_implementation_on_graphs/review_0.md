# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

- **`task_2_plan.md` — the leave-out file's write and its directory constant are not stated.** The task places the record under `RefusalStore`'s lock, but says nothing of the lock for `task_files/<percent-encoded branch>.leave-out`, which `leave_out_file()` writes into the same directory, and does not ask for the directory name as a `Final`. `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` wants a file kept beside the walk written whole, under that lock, in a subdirectory named by a `Final` constant (as `host/planning_files.py` → `PLANNING_FILES_DIRECTORY`). The rule speaks of a JSON record, and this file is an argument for the commit script, so have the module's docstring say that it is no record and how it is written.

- **`task_3_plan.md`, `task_5_plan.md`, `task_6_plan.md` — the new modules' docstrings are not called out.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires each new module to land with a docstring stating its rule and what it leaves out. Only Task 2 mentions one, while Task 12 relies on all of them (*"Each module's docstring owns its rule"*). Name it for `host/set_aside.py`, `host/screened_prompt.py` and `host/terminal_loop.py`, and for the changed rules of `host/loop_run.py`, `host/fix_item_entry.py` and `host/entry_loop.py`, whose docstrings state today's behaviour.

## Nice to Have

- **`task_3_plan.md` — `reopen_index_ticks` sits in `host/set_aside.py`.** Reopening a tick in the story index is a different job from copying files and putting them back. The docs catalog's counterpart has its own module, `host/catalog_ticks.py`. A module of its own would keep `set_aside.py` to one rule.
