### Task 19 — Update this repository's own copies of the shipped files

**Goal:** The copies this repository keeps of the files Task 13 changed are equal to their templates again.

**Depends on:** Task 13, which changed the templates named below.

### Targets

- `scripts/flow-walker.sh`, from `cli/templates/scripts/flow-walker.sh`
- `scripts/run-test-suite.sh`, from `cli/templates/scripts/run-test-suite.sh`
- `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md` and `harness-runs/test_fix_plans/README.md`, from the files of the same path under `cli/templates/state-dir/`

**Work:**

- [ ] Carry each template's change into its copy. The scripts are copied byte for byte. Where a README's copy already differs from its template in another place, keep that difference.

**Verification:**

- `git diff --no-index` between each script and its template prints nothing, and the scripts keep their executable mode.
- `git diff --no-index` between each README and its template prints only what it printed before this task.
