### Task 12 — Name the target list's owner in the run report

**Goal:** The run report's docstring names the module that owns the target list's format.

**Depends on:** Task 1: the docstring of `devscene-flow-host`'s `host/docs_target_list.py` owns the format. `plugin/instructions/docs_phase_instructions.md` → `## The target list`, which this docstring also names, goes with Task 19.

### Targets

- `devscene-run-report/src/devscene_run_report/records/review_round_phases.py`, module docstring

**Work:**

- [ ] The bullet on the target list names `devscene-flow-host`'s `host/docs_target_list.py` alone.

**Verification:**

- `git grep -n "docs_phase_instructions" -- devscene-run-report`: no hit.
- The diff touches the docstring alone.
