### Task 16 — Update this repository's own copies of the shipped files

**Goal:** This repository's self-adopted copies hold the text Task 12 gave their templates.

**Depends on:** Task 12, which changed the header of `cli/templates/scripts/flow-walker.sh` and the text of `cli/templates/state-dir/flow_progress/README.md`. This repository has no copy of `docs_catalog/README.md`, since it runs without the documentation phase.

### Targets

- `scripts/flow-walker.sh`
- `harness-runs/flow_progress/README.md`

**Work:**

- [ ] Copy the script's text from its template byte for byte. The copy keeps its own mode, `100755`.
- [ ] Bring `harness-runs/flow_progress/README.md` to the template's text, with `<state_dir>` written as this repository's copy already writes it.

**Verification:**

- `cmp cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` prints nothing.
- The README differs from its template only where it did before this branch.
