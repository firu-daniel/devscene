# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **No task updates `cli/src/core/writer.ts`'s re-run-contract table for the two new copied artifacts.** `.claude/context/conventions.md` → `## What accompanies a new unit of each kind`, the *A generated or copied artifact* row, requires "Its row in `cli/src/core/writer.ts`'s re-run-contract table with its write policy". The existing row reads *"The shipped Python packages under `<scriptsDir>/python/`"*. The workspace root's `pyproject.toml` and `uv.lock` sit under that directory and take the same policies, but they are not packages. Task 13 brings `docs/cli.md`'s copy of the row level, and no task touches the module header. Add `cli/src/core/writer.ts`, header table row only, to `task_5_plan.md`'s `### Targets`, so the row names the root files.
- **Three `**Verification:**` bullets talk about tree-guard runs, which belong to the loop and never to the plan** (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` points 4 and 7):
  - `task_6_plan.md`: "The tree guards over `cli/templates/scripts/**` run as `## The test-run rule` point 7 requires."
  - `task_8_plan.md`: "The tree guards registered over `cli/src/**/*.ts` and `cli/test/**/*.mjs` run as …"
  - `task_4_plan.md`: it names the guard file `tests/test_layers.py` only to say no run is owed, and adds "Do not run the `graphscene` suite for this unit".

  None of the three asks for a run that point 4 forbids, so none completes a failure sentence. They are still redundant. The last is a plan sentence that limits a unit's test runs, which point 4 says never cancels point 7. Drop all three.
- **The scope register leaves out `.claude/context/cli.md` → `## What this layer owns, and what it is not`.** That section says the layer *"owns the staging of `graphscene/` and `devscene-flow-host/` into `dist/python/` and their placement in an adopting repository"*. After Task 5, the layer also stages the repository root's `pyproject.toml` and `uv.lock`. These are files an adopter receives that do not sit under `cli/templates/` (`.claude/context/conventions.md` → `### Where a new responsibility goes`, *"a file a future adopter receives"*). The index's `## Context` argues that the placement is forced, and the argument holds. The ownership sentence it falsifies should still sit beside rows 1–10, recorded for the same supervised edit.
- **Outside this lens, noted as a lead for the plan-structure gate.** `task_2_plan.md` knowingly leaves `devscene-flow-host/tests/test_graphscene_dependency.py` → `test_the_manifest_sources_graphscene_from_the_editable_sibling` failing until Task 10. `task_5_plan.md` leaves eight `cli/test` suites failing to load until Tasks 6–8 move them. Each task says so itself. Both breaks are in tests the breaking task does not edit.

## Nice to Have
- `task_6_plan.md` says *"No other line of the library spells `pyproject.toml` or `uv.lock` as a workspace root file"*, but check 5's own refusal line spells `the lock <ws>/uv.lock`. Say whether that message builds the name from `HR_FLOW_HOST_WORKSPACE_FILES` or is an allowed message-only spelling, so the implementer does not have to choose.
