# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` — two Work steps need a live macOS check that a unit inside the session sandbox cannot make.** This is outside the architecture lens and is not gating. The **THE SEATBELT PROFILE** step 7 says *"The implementer settles these lines' exact forms on a real macOS host"*, and the process-group step says *"Confirm on bash 3.2 that the job's PGID is its PID"*. The story index's binding constraint says *"Every measured fact is taken by hand after the merge, never as a unit's evidence"*, and the plan's own premise is that `sandbox-exec` cannot be applied inside the session's Seatbelt sandbox (Task 6's `SG6`). So an unattended macOS unit cannot do either check. Restate both steps as derived-from-the-code choices recorded in the header and owed by hand to `docs/sandbox-verification.md` §11, or name the fallback the implementer takes when it cannot check. `task-plan-reviewer` owns this lens.

## Nice to Have

- No architecture finding. Every target sits in its tagged layer:
  - **`cli`:** Tasks 1–4. Each touches `cli/templates/scripts/…`, `cli/test/<kebab-case>.test.mjs` or `cli/templates/claude/…`.
  - **`plugin`:** Task 5, under `plugin/docs/`.
  - **`general`:** Tasks 6–9, under `docs/`.
- The new probe reuses `hr_host_kind_var`, which `cli/src/doctor/sandboxPrerequisites.ts` declares as a mirror, and adds no second classification (`.claude/context/conventions.md` → `### Where a new responsibility goes`, *"A responsibility that already has a home does not get a second one"*).
- The Seatbelt builder sits beside `lsg_bwrap_args_var` in the launcher that owns the gate sandbox.
- Task 2's `mktemp -d "${TMPDIR:-/tmp}/launch-sandboxed-gates.XXXXXX"` follows the explicit-template form that `cli/test/shipped-scripts-mktemp.test.mjs` enforces.
- The new suite reads one fixed file, so it is not a tree guard (`unit_loop_core.md` → `## The test-run rule`, point 8).
- No `**Verification:**` bullet names `commands.test`, a gate script or a test file that its task neither creates nor edits.
