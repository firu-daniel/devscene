### Task 18 — Update this repository's own copies of the shipped files

**Goal:** This checkout runs its own harness from `scripts/` and `harness-runs/`. Bring those copies to what Tasks 1 and 14 made of their templates.

**Depends on:** Tasks 1 and 14, which own the templates. This task changes no template.

### Targets

- `scripts/commit-on-branch.sh`
- `scripts/lib/unit-commit-lib.sh`
- `scripts/flow-walker.sh`
- `scripts/run-summary.sh`
- `harness-runs/flow_progress/README.md`

**Work:**

- [ ] Copy each of the four script files from its template under `cli/templates/scripts/`, byte for byte, with its file mode unchanged.
- [ ] Apply to `harness-runs/flow_progress/README.md` the change its template under `cli/templates/state-dir/` took, with the state directory spelled as that copy already spells it.

**Verification:**

- `cmp` finds each of the four script files equal to its template.
- `git diff --stat` for this task names no file outside the targets.
