### Task 2 — Pin `test --workers` and take the wrapper suite's `git` from the runner's `PATH`

**Goal:** Cover the wrapper's new parallel form, and make this suite use the same `git` as the process that runs it. The suite builds its own `PATH` starting at `/usr/bin`, so on a Mac every `git` call it makes goes through Apple's shim even when the round has put the real `git` first on `PATH`.

**Depends on:** Task 1, which added this to `scripts/python-service.sh`:

- `test --workers <n> [path...]` runs `uv run --frozen --no-sync --no-cache pytest -n <n> -rsfE [path...]`.
- It exits `2` with the usage line when `<n>` is missing or is not a positive whole number.
- It exits `2` with `python-service: package '<package>' has no parallel tests`, then the usage line, for every row but `devscene-flow-host`.
- It exits `3`, calling no `uv`, when no directory matches `<package>/.venv/lib/python*/site-packages/xdist`. The one stderr line contains `has no pytest-xdist` and names `bash scripts/python-service.sh provision`.
- Plain `test [path...]` is unchanged.

### Targets

- `cli/test/python-service.test.mjs`

**Work:**

- [ ] **`git` from the runner's `PATH`.** In `buildFixture`, create a directory under the case's own root that holds one symlink, `git`, to the first executable `git` on `process.env.PATH`, and put that directory first in `base`. Link only `git`: adding the directory `git` lives in could also bring in a real `uv` or `docker`, and the cases that need those absent would then skip. Take `git` out of the tools `basePath()` looks for, and update its doc comment.
- [ ] **The parallel call.** With the environment planted and an `xdist` directory under `lib/python3.11/site-packages/`, `--package devscene-flow-host test --workers 4` and the same with `tests/a.py` each record exactly one `uv` call with the arguments above, from the package's directory, and write nothing under `HOME`. A failing `uv` stub gives exit `1`.
- [ ] **Not provisioned.** With the environment planted but no `xdist` directory, the same command exits `3`, prints the line above and calls no `uv`. With no environment at all, it also exits `3`.
- [ ] **Refusals.** `--workers` with no value, with `0`, with `-1` and with `x` each exit `2` and call no `uv`. Each other row (`docs-retrieval-service`, `graphscene`, `devscene-run-report`) with `--workers 4` exits `2` with its refusal line followed by the usage line.
- [ ] **Header.** Add the parallel form and its exit `3` to the rule the suite's header states.

**Verification:**

- `npm test --workspace cli -- test/python-service.test.mjs` passes, and no case that ran before this change is now skipped or removed.
- `git` in the fixture's `PATH` resolves to the link first: assert it once, by resolving `git` on `base` with the suite's own `resolveOnBase`.
