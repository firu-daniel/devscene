### Task 4 — State 5 workers in the `devscene-flow-host` README

**Goal:** `devscene-flow-host/README.md` gives the parallel test command and gate 13j's worker count as they now are.

**Depends on:** Task 2, after which gate 13j calls `bash scripts/python-service.sh --package devscene-flow-host test --workers 5`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] In `## Running the toolchain`, change "The same tests on 4 parallel `pytest-xdist` workers" and the command under it to 5, so that the README gives the command the gate runs.
- [ ] In `## Gating`, change "Leg 13j runs the suite on 4 workers" to 5.

Do not say that 5 workers is faster, and do not explain the gate's duration here: `docs/development.md` does that.

**Verification:**

- `git grep -nE '4 parallel|--workers 4|on 4 workers' -- devscene-flow-host` prints nothing.
