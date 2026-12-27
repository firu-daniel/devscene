### Task 21 — Update this repository's own copies of the shipped files

**Goal:** The copies this repository keeps of the files Task 13 changed are equal to their templates again.

**Depends on:** Task 13, which changed the templates named below.

### Targets

- `scripts/flow-walker.sh`, from `cli/templates/scripts/flow-walker.sh`
- `harness-runs/flow_progress/README.md` and `harness-runs/improvement_observations/README.md`, from the files of the same path under `cli/templates/state-dir/`

This checkout keeps no copy of `docs_catalog/README.md`, because its own `phases.docs` is off.

**Work:**

- [ ] Carry each template's change into its copy. The script is copied byte for byte. Where a README's copy already differs from its template in another place, keep that difference.

**Verification:**

- `git diff --no-index` between the script and its template prints nothing, and the script keeps its executable mode.
- `git diff --no-index` between each README and its template prints only what it printed before this task.

**Deviations from plan:** `git diff --no-index` between the script and its template prints two mode lines (`100755` against `100644`) and no content hunk. The template is tracked non-executable, so the copy cannot both keep its executable mode and give an empty diff.
