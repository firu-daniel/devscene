### Task 7 — Park point: `uv.lock` holds `pytest-xdist` and the suite passes on 4 workers

**Goal:** Get `uv.lock` re-taken with `pytest-xdist` and committed, the environments provisioned, and the `devscene-flow-host` suite shown to pass in three consecutive runs on 4 workers and in one serial run. Fix any test that fails only when it runs beside others.

**Depends on:** Task 6, which added `pytest-xdist` to the `dev` group of `devscene-flow-host/pyproject.toml`, and Task 1, which added `test --workers <n>` to `scripts/python-service.sh`.

**Why a person does this.** Re-locking and provisioning reach the network and the shared `uv` cache, which the run's sandbox refuses. The four whole-suite runs are the maintainer's too: this unit never runs the whole suite, and never runs `lock`, `sync` or `provision`, or edits `uv.lock` by hand.

### Targets

- `uv.lock` (repository root): written and committed by the maintainer, never by this unit.
- Files under `devscene-flow-host/tests/`: only those the maintainer's answer shows failing on 4 workers. Expected: none.

**Work:**

- [ ] **Check the two conditions.** The lock is on the branch when `git show HEAD:uv.lock` has a `[[package]]` entry named `pytest-xdist`, and the `devscene-flow-host` entry's `dev` dependencies name it. The environment is provisioned when `devscene-flow-host/.venv/lib/python*/site-packages/xdist` exists.
- [ ] **Either condition fails, or no answer gives the results of the four runs:** change no file and return `outcome` `blocker` with this request, `<repo_root>` being the absolute root a bare `git rev-parse --show-toplevel` prints:

  > maintainer re-lock and test runs: in `<repo_root>` (this run's copy), outside the sandbox, run `bash scripts/python-service.sh --package devscene-flow-host lock`, then `git add uv.lock`, then `git commit -m "chore: Lock pytest-xdist for the flow host's tests"`, then `bash scripts/python-service.sh provision`. Then run `bash scripts/python-service.sh --package devscene-flow-host test --workers 4` three times in a row, and `bash scripts/python-service.sh --package devscene-flow-host test` once. Answer with the lock commit's hash and, for each of the four runs, its closing count line and every `FAILED` or `ERROR` line. No timing is needed.

- [ ] **Both conditions hold and all four runs passed with the same number of passed and skipped tests:** change no file and return `outcome` `park_point_landed`, its cause naming the lock's commit (`git log -1 --format='%h %s' -- uv.lock`).
- [ ] **Both conditions hold but a run failed, or the counts differ:** find what the named tests share with others (a path outside `tmp_path`, a wait too short for a busy machine, an order they depend on) and fix it in the test or its support module. Never skip, delete or loosen a test, and never pin tests to one worker to hide a shared resource. A limit that only guards against a hang may be raised. If the fault is in `devscene-flow-host/src/`, or cannot be found, return `blocker` naming the test and what is known.
- [ ] **After a fix:** record each cause and fix under `**Deviations from plan:**`, return `implemented`, and add a `flags` item saying that the maintainer repeats the four runs before merging.

**Verification:**

- The lock is read from `git show HEAD:uv.lock`, never from the working tree.
- With no fix needed, `git status --porcelain` lists no file this unit changed.
- After a fix, each test file this unit edited passes on its own, both as `bash scripts/python-service.sh --package devscene-flow-host test --workers 4 tests/<file>.py` and without `--workers 4`.
