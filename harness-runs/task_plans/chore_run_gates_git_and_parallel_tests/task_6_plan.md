### Task 6 — Declare `pytest-xdist` and document the parallel test run in `devscene-flow-host`

**Goal:** Add the parallel test runner to the package's development tools and describe the parallel run in the package's README.

**Depends on:** Tasks 1 and 3. `bash scripts/python-service.sh --package devscene-flow-host test --workers <n> [path...]` runs the suite on `<n>` workers and exits `3` when the environment has no `pytest-xdist`. Gate 13j calls it with `--workers 4`.

**Where this task stops.** It does not touch `uv.lock` or any environment: re-locking reaches the network, so the maintainer does it at Task 7's park. Until then the manifest names a tool the lock does not hold, which breaks no leg: every leg runs with `--frozen --no-sync`, and the parallel form exits `3`.

### Targets

- `devscene-flow-host/pyproject.toml`
- `devscene-flow-host/README.md`

**Work:**

- [ ] **`pyproject.toml`.** Add `"pytest-xdist"` to `[dependency-groups] dev`, after `"pytest"`, unpinned as its neighbours are. It is a tool, so it never goes in `[project] dependencies`. Leave `addopts` alone: putting `-n` there would make every single-file run parallel and take the serial run away.
- [ ] **README → `## Running the toolchain`.** After the `test` command, add the parallel form in its own fenced block: `bash scripts/python-service.sh --package devscene-flow-host test --workers 4`. Say that it runs the same tests as the serial command. State the rule it puts on every test in the suite: a test may run beside any other and in any order, so it writes only under its own `tmp_path` and depends on no other test.
- [ ] **README → `## The lock follows GraphScene` and `## Gating`.** A change to a member's `dev` group needs the re-lock too, and `tests/test_graphscene_dependency.py` checks runtime dependencies only, so it does not catch a missed one. In `## Gating`, say that gate 13j runs the suite on 4 workers.

**Verification:**

- `commands.typecheck` passes.
- `git diff` shows `pytest-xdist` in the `dev` group only, and `uv.lock` unchanged.
