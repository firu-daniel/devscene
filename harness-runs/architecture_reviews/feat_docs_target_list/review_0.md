# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md`: `DOCS_TARGETS` lands in a module whose own docstring excludes it.**
   The only planned Python user of the name is `devscene-run-report/src/devscene_run_report/records/docs_targets.py`. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` says a run-artifact name "one module alone uses stays in that module", and the `branch_artifacts.py` docstring lists such a name under *"Deliberately not covered"*. `task_run_review.py` → `DISPATCH_ADDITIONS_DIRECTORY` follows that rule. Against it, `.claude/context/devscene-run-report.md` → `## Records, and how one is read` says per-branch paths are composed from `branch_artifacts`'s names, which supports the placement. The two rules pull apart, so this is not a Must Fix.
   **Fix:** either keep the constant in `branch_artifacts.py` and have Task 4 also correct the docstring's exclusion so that it admits this name, or define the `Final` in `docs_targets.py` and drop Task 4, with the references to it in Tasks 5 and 6.

2. **`task_2_plan.md` / `task_6_plan.md`: a shared instruction file starts using the `<commit_call>` binding, and nothing records it.**
   `plugin/instructions/docs_phase_instructions.md` uses no mode-contract binding today. Task 2 makes it use `<commit_call>`. `docs/instruction-files.md` → `### Files that declare bindings` is the registry `.claude/context/plugin.md` → `## Registries — a name routed to an implementation` names, and it lists the one other shared non-entry file that uses this binding, `unit_loop_core.md`, which declares it itself. Both autonomous forks that run the docs phase bind the name, so no run halts.
   **Fix:** have Task 2 declare the binding in the instruction file, as `unit_loop_core.md` → `## Mode contract — bindings this file uses` does, and have Task 6 add the file to that registry list.

3. **`task_5_plan.md`: the new reader's `Final` constants are not called out.**
   `.claude/context/devscene-run-report.md` → `## What accompanies a new unit here` (row *A reader, or a new field on one*) requires `Final` name constants in the reader's own module. The task names the dataclasses, the docstring and the test cases, but not the constants for the section heading, the `- result:` / `- reason:` / `cause:` markers and the result values.
   **Fix:** add that requirement to the `docs_targets.py` Work bullet.
