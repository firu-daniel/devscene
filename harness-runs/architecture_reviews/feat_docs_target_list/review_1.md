# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md`: `DOCS_TARGETS` lands in a module whose docstring excludes a name one module uses.**
   The only planned Python user is `devscene-run-report/src/devscene_run_report/records/docs_targets.py`. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` keeps a name one module alone uses in that module, and `branch_artifacts.py` says the same under *"Deliberately not covered"*. `.claude/context/devscene-run-report.md` → `## Records, and how one is read` composes per-branch paths from `branch_artifacts`'s names, which supports the plan. The two rules pull apart and no layer boundary is crossed, so this is not a Must Fix.
   **Fix:** have Task 4 also correct that docstring entry so it admits this name, or define the `Final` in `docs_targets.py` and drop Task 4 with its references in Tasks 5 and 6.

2. **`task_2_plan.md` / `task_6_plan.md`: `docs_phase_instructions.md` starts using the `<commit_call>` binding, and nothing registers it.**
   `docs/instruction-files.md` → `### Files that declare bindings` is a registry `.claude/context/plugin.md` → `## Registries — a name routed to an implementation` names. It lists `unit_loop_core.md`, the other shared file that uses this binding and declares it itself. Both autonomous forks that run the docs phase bind `<commit_call>`, so no run halts on it.
   **Fix:** have Task 2 declare the binding in the instruction file, and have Task 6 add the file to that list.

3. **`task_5_plan.md`: the new reader's `Final` constants are not called out.**
   `.claude/context/devscene-run-report.md` → `## What accompanies a new unit here` (row *A reader, or a new field on one*) requires `Final` name constants in the reader's own module. The `docs_targets.py` bullet names the dataclasses, the errors, the docstring and the tests, but not the constants for the section heading, the `- result:`, `- reason:` and `cause:` markers, and the result values. The plan does not ask for inline literals, and the implementer reads that document, so no wrong result follows from the text itself.
   **Fix:** add the requirement to that Work bullet.
