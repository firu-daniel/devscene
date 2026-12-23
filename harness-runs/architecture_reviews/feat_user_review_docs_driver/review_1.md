# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **No task updates the narration-prefix list in `commands/run_driver.py`** — `task_11_plan.md`. The module docstring of `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` lists each row's prefix, `[roundgates-drive] ` and `[roundstats-drive] ` among them. Task 11 adds `[rounddocs-drive] ` in `host/phases.py` without naming this file as a target, so the list goes out of date. Rule source: `.claude/context/devscene-flow-host.md` → `## Shared code and constants`, each row's lines narrated under its phase prefix. Add the file to Task 11's targets, docstring only, with the new prefix between those two.
2. **`INDEX.md` has an owner that the task does not name** — `task_7_plan.md`. `unfinished_docs_paths` returns `INDEX.md` when `docs.root` is the repository root. The name is `INDEX_FILENAME` in `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`, and `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import such a name from its owner. Say that `host/open_docs_step.py` imports it.

## Nice to Have

1. **The opening of the new test-support module is not stated** — `task_14_plan.md`. `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` has a test-support module open with *"The rule this module exists to enforce"*. The task says only what the docstring of `review_docs_drive_run.py` leaves out.
