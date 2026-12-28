# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_6_plan.md` — a Verification bullet names a tree guard the task neither creates nor edits.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 (*"No plan names a tree guard the task neither creates nor edits"*).
   `tests/test_boundary.py` is registered in `devscene.config.json` → `treeGuards` over `devscene-flow-host/src/devscene_flow_host/**` and `devscene-flow-host/pyproject.toml`. It is not among Task 6's `### Targets`, and neither target matches those globs, so point 7 does not select it either. The bullet is also wrong about what that file checks: its docstring says *"`tests/` is not scanned"*. The rule for test modules is `.claude/context/devscene-flow-host.md` → `## What it may depend on`, which a reviewer checks by reading.
   **Raised against:** "`test_boundary.py`'s rule is kept: no test module imports `devscene_run_report`."
   **Must hold:** Task 6 names no tree guard, and its check that no test module imports `devscene_run_report` is one that can see `devscene-flow-host/tests/`.
   **Class:** Wrong build
   **Failure:** If the implementer carries out the bullet "`test_boundary.py`'s rule is kept: no test module imports `devscene_run_report`", then it runs `tests/test_boundary.py`, a run point 4 forbids the plan to ask for, and that run passes even when a module under `tests/` does import `devscene_run_report`.
   **Fix:** Replace the bullet with a check by grep that names no guard file: `git grep -nE "^\s*(from|import) devscene_run_report" -- devscene-flow-host/tests` has no hit. Cite `.claude/context/devscene-flow-host.md` → `## What it may depend on` as the rule.

## Should Fix
- **`task_6_plan.md` — the flow host's suite comes to run another layer's source, and no task records it.** The planted `run-summary.sh` runs `devscene_run_report.commands.run_summary` from `devscene-run-report/src`. The package dependency points the other way (`devscene-run-report` depends on `devscene_flow_host.records`), and `.claude/context/devscene-flow-host.md` → `## What it may depend on` and `devscene-flow-host/README.md` → `## What it may depend on` keep the tests off *"another layer's source"*. Both state this for imports, and a child process is not one, so it is no breach. Still, a change to the summary's wording in `devscene-run-report` can now fail this suite. Have Task 16 add the child-process use to the README's paragraph on the tests' boundary, beside the sentence on reading a tracked file.
- **`task_16_plan.md` — the README's `## The layers` table is not in the Work.** The `host` row lists the layer's modules and their names. Task 2 adds `answered_before_commit`, Task 4 adds `host/round_at_work.py` with two functions, and Task 5 renames `open_step_header`, which that row names today. Add a bullet that updates the row, or it keeps a name that no longer exists.
- **`task_4_plan.md` — the docstring of the new `host/round_at_work.py` is not called out.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires a module docstring that states its rule and what it leaves out. The task's docstring bullet covers `engine_run.py`, `EngineRequest` and `EngineOutcome` only. Name the new module there.
- **`task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md` — the headers of the new test files are not called out.** `test_terminal_review_digest_row.py`, `test_terminal_review_complete_row.py` and `test_round_at_work.py` each owe the opening *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`). Tasks 8, 11 and 12 mention their files' docstrings; these three do not.

## Nice to Have
- **`task_24_plan.md` — "the report file with its two owners".** `.claude/context/plugin.md` → `## The placeholder vocabulary` gives a run-artifact path shape one owner, the file that states it. Call `user_review_fixes_instructions_autonomous.md`, which writes the file, the owner, and `user_review_fix_plan_writing_instructions_autonomous.md` its reader.
