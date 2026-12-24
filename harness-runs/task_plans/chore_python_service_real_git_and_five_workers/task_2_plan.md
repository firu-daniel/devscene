### Task 2 — Run gate 13j on 5 workers

**Goal:** `scripts/run-gates.sh` runs the `devscene-flow-host` tests on 5 `pytest-xdist` workers instead of 4.

**Why 5 is safe.** The maintainer ran the whole suite on 2026-12-24, on `dev` at `529e09c15`: twice on 4 workers and twice on 5. All 6,013 tests passed each time. The figures do not show that 5 is faster, so no comment may say it is.

**What this task leaves to others.** Task 3 updates the assertion in `cli/test/run-gates-python-gate.test.mjs` that pins the old command. Tasks 4 and 5 update the documentation.

### Targets

- `scripts/run-gates.sh`

**Work:**

- [ ] In the `13j)` arm, change `--workers 4` to `--workers 5`. The arm then calls exactly `bash scripts/python-service.sh --package devscene-flow-host test --workers 5`. Change no other arm and nothing in `python_gate`.
- [ ] In the header, change "Leg 13j runs its suite on 4 `pytest-xdist` workers" to 5.

**Verification:**

- `git grep -nE 'workers 4|on 4 ' -- scripts/run-gates.sh` prints nothing.
- The diff changes only the arm and the header sentence, so the grading is the same: exit `3` is still `BLOCKED` and a failing test still fails the gate.
- `bash scripts/typecheck.sh` passes.
