### Task 5 — Re-lock park point: the root uv.lock with devscene-run-report is committed and its environment provisioned

**Goal:** Get the workspace's one lock, the repository-root `uv.lock`, re-taken with `devscene-run-report` as a member, and committed on the branch. Then get the new package's gate environment `devscene-run-report/.venv` synced, so that Tasks 6 to 9 can run their tests. Both reach the network and the shared `uv` cache, so they run only outside the sandbox, and the task prompt makes the re-lock the maintainer's step (`2026-12-15: the re-lock and the scripts/python/ link the new workspace member needs are the maintainer's steps`). This task checks both conditions and, where either fails, parks with the exact commands.

**Depends on:**

- **Task 3** wrote `devscene-run-report/pyproject.toml` with `dependencies = ["devscene-flow-host"]`, `[tool.uv.sources] devscene-flow-host = { workspace = true }` and the final `dev` group. It also added the member to the root `pyproject.toml`, and added the `devscene-run-report` row to `scripts/python-service.sh`.
- **Task 4** committed the `scripts/python/devscene-run-report` link. The walker environment's re-provisioning named below syncs through `scripts/python/`.
- **Task 2** changed `devscene-flow-host/pyproject.toml`'s console scripts. The walker environment takes its console scripts from the manifests as they stand when it is built.

**Where this layer stops.** This task changes no file. It never runs `uv`, `bash scripts/python-service.sh lock|sync|provision` or `bash scripts/flow-host-provision.sh`, and never writes `uv.lock` by hand.

The walker environment `scripts/python/.venv` is re-provisioned as the request's third command. Its state is **not** checked here: it is untracked, and a fresh run copy rebuilds it from the main checkout's packages, so a check on it could not be honoured on resume. Task 13 reads it and skips where it predates this branch.

### Targets

- `uv.lock` (repository root) — written and committed by the maintainer, never by this unit.

**Work:**

- [ ] Read the lock off `HEAD` with `git show HEAD:uv.lock`, never off the working tree. It is **on the branch** when:
  - its `[manifest]` table's `members` lists exactly `devscene-flow-host`, `devscene-run-report` and `graphscene`, in whatever order `uv` writes;
  - its `[[package]]` entry named `devscene-run-report` has `source = { editable = "devscene-run-report" }`;
  - that entry's `[package.metadata] requires-dist` names `devscene-flow-host` and no other runtime dependency.

  The **environment is provisioned** when `devscene-run-report/.venv/pyvenv.cfg` exists.
- [ ] **Both hold:** change no file and return `implemented`. Under `**Deviations from plan:**` record the lock's commit (`git log -1 --format=%h -- uv.lock`) and the exact `source` and `requires-dist` forms read. Also record, for information only, whether `scripts/python/.venv/bin/devscene-run-reports` is executable.
- [ ] **The lock is not on the branch:** change no file and return `outcome` `blocker` with this request. `<repo_root>` is the absolute root of this run copy, from a bare `git rev-parse --show-toplevel`:

  > maintainer re-lock: in `<repo_root>` (this run's copy), outside the sandbox, run `bash scripts/python-service.sh --package devscene-flow-host lock`, which re-locks the whole workspace into the root `uv.lock`, then `git add uv.lock` and `git commit -m "chore: Lock the Python workspace with devscene-run-report"`; then run `bash scripts/python-service.sh provision` and `bash scripts/flow-host-provision.sh`; answer with the lock commit's hash.

- [ ] **The lock is on the branch but the environment is not provisioned:** return `outcome` `blocker` with this request:

  > maintainer provision: in `<repo_root>` (this run's copy), outside the sandbox, run `bash scripts/python-service.sh provision` and `bash scripts/flow-host-provision.sh`; answer when both have exited 0.

  Name no other route, and never run either command yourself.

**Verification:**

- `git status --porcelain` lists no file this unit changed.
- The lock conditions are read off `git show HEAD:uv.lock` itself, never off a working-tree copy.

**Deviations from plan:** None to the spec; the both-hold record follows. Read off `git show HEAD:uv.lock` after the maintainer's re-lock (answer_2).
- Lock commit: `171b648b chore: Lock the Python workspace with devscene-run-report` (`git log -1 --format='%h %s' -- uv.lock`).
- `[manifest] members`: `devscene-flow-host`, `devscene-run-report`, `graphscene`.
- `devscene-run-report` entry: `source = { editable = "devscene-run-report" }`; `[package.metadata] requires-dist = [{ name = "devscene-flow-host", editable = "devscene-flow-host" }]` — no other runtime dependency.
- `devscene-run-report/.venv/pyvenv.cfg` exists (`test -f`).
- Information only: `scripts/python/.venv/bin/devscene-run-reports` is executable (`test -x`).
- No code file changed; `git status --porcelain` lists only `harness-runs/improvement_observations/refactor_run_summary_package.md`, which this unit did not touch.
