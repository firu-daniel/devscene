### Task 23 — Update this repository's own copies of the shipped files

**Goal:** The copies this repository keeps of the files Task 15 changed are equal to their templates again.

**Depends on:** Task 15, which changed the templates named below.

### Targets

- `scripts/flow-walker.sh`, `scripts/run-summary.sh` and `scripts/prompt-injection-screen.sh`, from the files of the same name under `cli/templates/scripts/`
- `harness-runs/clarification_digests/README.md`, `harness-runs/flow_progress/README.md`, `harness-runs/run_summaries/README.md` and `harness-runs/scratch/README.md`, from the files of the same path under `cli/templates/state-dir/`

**Work:**

- [ ] Carry each template's change into its copy. The scripts are copied byte for byte. Where a README's copy already differs from its template in another place, keep that difference.

**Verification:**

- `git diff --no-index` between each script and its template prints no content hunk, and each script keeps its executable mode.
- `git diff --no-index` between each README and its template prints only what it printed before this task.
