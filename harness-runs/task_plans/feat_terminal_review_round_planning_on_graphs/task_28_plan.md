### Task 28 — Update this repository's own copies of the shipped files

**Goal:** The copies `init` wrote into this checkout match the shipped files Tasks 18 and 20 changed.

**Depends on:** Tasks 18 and 20.

### Targets

- `scripts/flow-walker.sh`
- `scripts/prompt-injection-screen.sh`
- `harness-runs/flow_progress/README.md`
- `harness-runs/improvement_observations/README.md`
- `harness-runs/plan_revisions/README.md`

**Work:**

- [ ] Carry each change of `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/prompt-injection-screen.sh` and the three READMEs under `cli/templates/state-dir/` into its copy. A README copy differs from its template only where `init` fills in a value of this repository.

**Verification:**

- `git diff --no-index` between each template and its copy shows only what it showed before these tasks.
- The file modes of the two scripts are unchanged.
