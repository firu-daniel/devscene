### Task 16 — Copy the changed graphs into this repository's own `scripts/flows/`

**Goal:** The graphs this repository runs itself with are the ones it ships.

**Depends on:** Task 1, which changed the four graphs under `cli/templates/scripts/flows/`.

This repository has adopted its own harness, so `scripts/flows/` holds byte-for-byte copies of the shipped graphs, and a branch that changes a graph changes both. The shell scripts under `scripts/` are re-rendered in a branch of their own after a merge, so the comment changes to `launch-sandboxed-gates.sh` and `run-test-suite.sh` are not copied here.

### Targets

- `scripts/flows/task_run_gates.graph.json`
- `scripts/flows/user_review_run_gates.graph.json`
- `scripts/flows/task_docs_survey.graph.json`
- `scripts/flows/user_review_docs_survey.graph.json`

**Work:**

- [ ] Make each file byte-identical to the file of the same name under `cli/templates/scripts/flows/`.

**Verification:**

- `diff -rq cli/templates/scripts/flows scripts/flows` prints nothing.
