# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_4_plan.md` — say where a shared piece goes when it leaves `run_gates_run.py`.** The target line reads *"only where a piece both rows need moves out of it"*, but names no module that receives it, and `### Targets` lists none. `host/review_gates_run.py` already imports from `host/run_gates_run.py`, so a piece both rows need can stay there and be imported. If it moves, name the owning module under `host/`, with the docstring `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires for a new one. Never move it into `host/review_gates_run.py`, which would turn that import around.
- **`task_20_plan.md` — name the `next:` bullet in `## 10. Other notes` of `docs/instruction-files.md`.** That bullet says a user-review round hands over at *"the first open entry after `RU`: in a new round `R4`, or `RG` where `R4` is `[-]`"*, which Tasks 5 and 6 make false. The task's verification grep reaches it, but no Work bullet covers section 10.

## Nice to Have

- **`task_4_plan.md`, `task_7_plan.md`, `task_9_plan.md`, `task_10_plan.md`, `task_11_plan.md` — name the header of each new test file.** Each creates a `test_*.py` file. `.claude/context/conventions.md` → `## The testing bar` requires its module docstring to open *"The rule this file exists to enforce"*. The tasks say at most what else the docstring holds.
