### Task 4 — Add the target list's path to the branch artifact names

**Goal:** Give the docs phase's target list its one Python name, so the run summary's reader composes the path from the owner of branch artifact names.

**Where this task stops.** It adds a constant. Task 5 reads the file, in `devscene-run-report/`. Nothing in the run driver changes: a task run with docs on still hands off at the `Dd` entry.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/tests/test_branch_artifacts.py`

**Work:**

- [ ] `branch_artifacts.py`: add `DOCS_TARGETS: Final = "{state_dir}/docs_catalog/{branch}_doc_targets.md"` beside the other templates. The module docstring says each value is a path `plan_orchestration_instructions_core.md` → `## Setup` names; add that `DOCS_TARGETS` is the path `plugin/instructions/docs_phase_instructions.md` names.
- [ ] `test_branch_artifacts.py`: assert the constant's value as a literal. The existing value test covers names moved from a `host` module, which this one is not, so add a separate case.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_branch_artifacts.py` passes.
- The template has only the `{state_dir}` and `{branch}` fields.
