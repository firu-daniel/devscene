# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_8_plan.md`: the log directory's name goes to a module whose rule excludes it.** `### Targets` lists `records/branch_artifacts.py` "(the log directory's name)". `.claude/context/devscene-flow-host.md` → `## Shared code and constants` says *"a name one module alone uses stays in that module"*. No module under `devscene-flow-host/src/` names `autonomous_logs` today, and the plan gives the name one user. Define it as a `Final` in the module that composes the record's path, or name the second module that will use it.
2. **`task_3_plan.md`: the new reader's unreadable shape has no stated outcome.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A record reader*, asks for a `RecordError` case per unreadable shape asserting the exact message. The task lists the input "bytes that are not UTF-8" without its result. State that `read_session_notes` raises a `RecordError` naming the file, and that `test_session_notes.py` asserts its text.
3. **`task_3_plan.md`: the new reader's docstring is not called out.** The same row asks for a docstring that names the bash reader the record is read as, or says there is none. Say that `records/session_notes.py` states there is none and names the document whose form it follows, `## Override I` of the task fork. Add the source of `SESSION_OBSERVATIONS` to the `records/branch_artifacts.py` docstring, which states where each path comes from.

## Nice to Have
1. **`task_18_plan.md`, `task_19_plan.md`, `task_20_plan.md`, `task_21_plan.md`, `task_22_plan.md`, `task_24_plan.md`, `task_26_plan.md`:** the bullet that the selected tree guards pass repeats what `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 already has every unit do. It names no guard and asks for no forbidden run, so it can go.
