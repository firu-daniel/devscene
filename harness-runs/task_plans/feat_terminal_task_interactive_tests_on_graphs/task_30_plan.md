### Task 30 — Update this repository's own copies and its graph check

**Goal:** The files `init` wrote into this checkout match the shipped ones this branch changed, and the workspace's schema check covers the new graph.

**Depends on:** Task 2, which created `cli/templates/scripts/flows/task_interactive_tests.graph.json`. Task 25, which changed the other shipped files.

### Targets

- `scripts/flows/task_interactive_tests.graph.json` (new)
- `scripts/flow-walker.sh`
- `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md`
- `package.json`

**Work:**

- [ ] Copy the graph and `flow-walker.sh` byte for byte from `cli/templates/scripts/`.
- [ ] Bring the three READMEs in line with their templates under `cli/templates/state-dir/`, rendered for this repository as the present copies are. `phases.qa` is off here, so there is no `harness-runs/qa_reviews/` to update.
- [ ] `package.json`: the script that validates the shipped flow graphs lists the new one beside `task_run_gates.graph.json`, in both places if it names both copies.

**Verification:**

- `diff cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` and the same for the graph print nothing.
- Every graph under `cli/templates/scripts/flows/` is named by the validation script.
