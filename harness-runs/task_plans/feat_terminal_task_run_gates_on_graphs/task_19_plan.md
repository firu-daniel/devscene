### Task 19 — Update this repository's own copies of the shipped files

**Goal:** This repository's self-adopted copies hold the text Task 15 gave their templates.

**Depends on:** Task 15, which changed the headers of `cli/templates/scripts/flow-walker.sh` and `cli/templates/scripts/run-test-suite.sh` and the text of `cli/templates/state-dir/flow_progress/README.md`.

### Targets

- `scripts/flow-walker.sh`
- `scripts/run-test-suite.sh`
- `harness-runs/flow_progress/README.md`

**Work:**

- [ ] Copy each changed script from its template byte for byte, with its mode.
- [ ] Bring `harness-runs/flow_progress/README.md` to the template's text, with `<state_dir>` written as this repository's copies already write it.

**Verification:**

- `cmp cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` and `cmp cli/templates/scripts/run-test-suite.sh scripts/run-test-suite.sh` print nothing.
- The README differs from its template only where it did before this branch.
