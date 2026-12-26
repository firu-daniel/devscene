### Task 23 — Update this repository's own copies of the shipped files

**Goal:** This repository's self-adopted copies hold the text Task 18 gave their templates.

**Depends on:** Task 18, which changed the headers of `cli/templates/scripts/flow-walker.sh` and `cli/templates/scripts/run-summary.sh` and the four state-directory READMEs below.

### Targets

- `scripts/flow-walker.sh`
- `scripts/run-summary.sh`
- `harness-runs/flow_progress/README.md`
- `harness-runs/improvement_observations/README.md`
- `harness-runs/clarification_digests/README.md`
- `harness-runs/run_summaries/README.md`

**Work:**

- [ ] Copy each script's text from its template byte for byte. The copies keep their own mode, `100755`.
- [ ] Bring each README to its template's text, with `<state_dir>` written as this repository's copy already writes it.

**Verification:**

- `cmp cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` and `cmp cli/templates/scripts/run-summary.sh scripts/run-summary.sh` print nothing.
- Each README differs from its template only where it did before this branch.
