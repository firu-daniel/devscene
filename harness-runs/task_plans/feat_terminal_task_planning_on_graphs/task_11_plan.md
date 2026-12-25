### Task 11 — Free the flow host from the planning instructions the session loses

**Goal:** The flow host cites, and one of its tests pins, sections of `plugin/instructions/task_plan_writing_instructions_autonomous.md` that Task 18 removes. Point each at the owner that stays, so that every later commit passes.

**Where this task stops.** It edits no plugin file. `## Override 2`, `## Override 4` and `## Override 6` still exist when it lands.

### Targets

- `devscene-flow-host/tests/test_review_literals.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`

**Work:**

- [ ] `test_review_literals.py`: drop the half of check 1 that reads the planning file's `## Override 2` → (a), with its constants, its reader entry and its changed-copy case. The other half, over `plugin/instructions/plan_orchestration_instructions_core.md`, and checks 2 to 4 stay. Update the module docstring.
- [ ] `commit_points.py` and `planning_functions.py`: docstrings only. State the commit kinds and their `--flip` as this package's own rule, and name `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` for the paths and subjects, in place of the Override citations.

**Verification:**

- `test_review_literals.py` passes, and its remaining changed-copy cases still fail on a changed literal.
- `git grep -n "Override" -- devscene-flow-host/src/devscene_flow_host/host/commit_points.py devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` has no hit that names the planning file.
