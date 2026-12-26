### Task 20 — Update this repository's own copies of the shipped files

**Goal:** The copies this repository uses itself match the shipped files Task 14 changed.

**Depends on:** Task 14, which changed the header of `cli/templates/scripts/flow-walker.sh` and two READMEs under `cli/templates/state-dir/`.

### Targets

- `scripts/flow-walker.sh`
- `harness-runs/flow_progress/README.md`
- `harness-runs/improvement_observations/README.md`

**Work:**

- [ ] `scripts/flow-walker.sh` becomes the template byte for byte, its mode unchanged.
- [ ] The two READMEs take the same changes as their templates, with `<state_dir>` written as `harness-runs` where the copy already has it so.

**Verification:**

- `diff cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` prints nothing.
- `diff` of each README with its template shows only the rendered state directory.
