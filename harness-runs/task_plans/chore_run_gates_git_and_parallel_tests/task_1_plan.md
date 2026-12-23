### Task 1 — Add `test --workers <n>` to `scripts/python-service.sh`

**Goal:** Give the Python toolchain wrapper a way to run a package's `pytest` suite on several workers, which answers "not provisioned" (exit `3`) when the package's environment has no `pytest-xdist`. Gate 13 grades exit `3` as `BLOCKED` and exit `1` as a failure, so an environment synced before this branch must never reach `pytest` with an option it does not know.

**Where this task stops.** It changes the wrapper only:

- Task 2 pins the new form in `cli/test/python-service.test.mjs`.
- Task 3 makes gate 13j call `bash scripts/python-service.sh --package devscene-flow-host test --workers 4`.
- Task 6 adds `pytest-xdist` to `devscene-flow-host/pyproject.toml`. Until the maintainer has re-locked and provisioned (Task 7), the new form exits `3` in this checkout, which is correct.

### Targets

- `scripts/python-service.sh`

**Work:**

- [ ] **Package table.** Add a row field `row_parallel_tests` to `package_row`: `yes` for `devscene-flow-host`, empty for the other three rows. The other packages' tests stay serial on this branch.
- [ ] **The `test)` arm.** Accept `--workers <n>` only as the first argument after `test`. Every other argument is still forwarded verbatim, and plain `test [path...]` builds exactly the `pytest` call it builds today. With `--workers`, in this order:
  1. A missing `<n>`, or one that does not match `^[1-9][0-9]*$`, prints the usage line and exits `2`.
  2. A row with an empty `row_parallel_tests` prints `python-service: package '<package>' has no parallel tests`, then the usage line, and exits `2`.
  3. `require_env` runs, as for every leg.
  4. When no directory matches `"$UV_PROJECT_ENVIRONMENT"/lib/python*/site-packages/xdist`, print one stderr line and exit `3`: `python-service: not provisioned: the environment at <UV_PROJECT_ENVIRONMENT> has no pytest-xdist, which --workers needs; run bash scripts/python-service.sh provision outside the sandbox (a run copy's bootstrap runs it)`.
  5. Otherwise run `graded uv run --frozen --no-sync --no-cache pytest -n <n> -rsfE "$@"`, with the remaining arguments after `-rsfE`.
- [ ] **Why `-rsfE`.** The package's `addopts` carries `-rs`, which replaces `pytest`'s default summary, so today no `FAILED <test id>` line is printed. `-rsfE` keeps the skip reasons and prints the failed and errored test ids last, where a reader of the log's tail finds them. Say this in one comment at the call.
- [ ] **Usage and header.** Update `usage()` and the header's `test` entry to `test [--workers <n>] [path...]`. State in the header what `--workers` does, which row serves it, the new exit `2` case and the new exit `3` case (an environment without `pytest-xdist`).

**Verification:**

- `commands.typecheck` passes. It parses the script under `/bin/bash`, which is bash 3.2 on macOS, so use no newer construct. An empty `"$@"` is safe under `set -u`; an empty array is not.
- `bash scripts/python-service.sh --package graphscene test --workers 4` exits `2` with the "has no parallel tests" line, and `bash scripts/python-service.sh --package devscene-flow-host test --workers 0` exits `2` with the usage line. Neither starts a test.
- Reading the diff shows that the plain `test` call is unchanged, argument for argument.
