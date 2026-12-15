### Task 11 — Bring python-service.sh, the self-adopted scripts and the scripts/python links level

**Goal:** This repository has adopted its own harness. So `scripts/` at the root holds `init`'s byte-for-byte copies of the outer-loop scripts, and `scripts/python/` holds links to the packages at the root rather than copies. `init` skips writing the Python tree in the harness's own repository (`.claude/context/conventions.md` → `## Documents of record`; `docs/cli.md`'s re-run-contract row for the shipped Python packages). Bring three things level with the workspace:

- the hand-written `scripts/python-service.sh` header;
- the self-adopted copies of the templates this branch changed;
- `scripts/python/`, which needs the two workspace root links beside its package links.

That makes this repository's own walker and provisioning see the same workspace an adopter gets.

**Depends on:**

- **Task 1** wrote the root `pyproject.toml` (`[tool.uv.workspace] members = ["graphscene", "devscene-flow-host"]`, `exclude = ["docs-retrieval-service"]`).
- **Task 3** committed the root `uv.lock`.
- **Task 6** changed, under `cli/templates/scripts/`: `lib/harness-run-lib.sh` (`HR_FLOW_HOST_PACKAGES`, the workspace provisioning, `hr_flow_host_missing`'s workspace check, `hr_flow_host_exec`'s list-built `PYTHONPATH` and `--project <py>`), `flow-walker.sh`, `run-summary.sh`, `autonomous-watcher.sh`, `flow-host-provision.sh` and `setup-worktree.sh`.
  - `hr_flow_host_missing` returns **`2`** for a missing `<scripts_dir>/python/pyproject.toml` or `uv.lock`, printing `no flow host workspace at <scripts_dir>/python (no <file>)`. Every other cause returns `1`.
  - On status `2`, `flow-walker.sh` prints `flow-walker: the flow host workspace is incomplete (<cause>): run npx devscene init --upgrade`, and `run-summary.sh` prints `run-summary: the flow host workspace is incomplete (<cause>): run npx devscene init --upgrade`, each exiting `2`. `autonomous-watcher.sh` → `planning_driver_ready` gives the off reason `the flow host cannot run devscene-run-driver (<cause>): run npx devscene init --upgrade`. On status `1` all three keep their `flow-host-provision.sh` lines.
  - In this repository, `scripts/python/pyproject.toml` and `scripts/python/uv.lock` are links this task creates. So until the third Work bullet lands, the copied scripts answer this checkout with the status-`2` lines. An outer-loop script is copied verbatim, with no substitution (`cli/test/outer-loop-scripts.test.mjs` header), so a byte copy is exactly what `init` writes.
- **Task 8** made `cli/src/generators/writeProtection.ts` and `doctor`'s `flow-host` check treat a link at `scripts/python/pyproject.toml` or `scripts/python/uv.lock` as they treat a package link.

**Where this layer stops.** Copy and link only. No template is edited here. The permission profiles under `.claude/` are not touched: they are write-protected in a run. This checkout's environment `scripts/python/.venv` and the per-package gate environments are **not** rebuilt. That is the maintainer's post-merge step, `bash scripts/flow-host-provision.sh` and `bash scripts/python-service.sh provision`, outside the sandbox. No implementer runs either, nor `uv` (`.claude/context/conventions.md` → `## The stack, in the words the rules below use`).

### Targets

- `scripts/python-service.sh` — header comment only.
- The self-adopted twins of the template scripts this branch changed, derived below. They are expected to include `scripts/lib/harness-run-lib.sh`, `scripts/flow-walker.sh`, `scripts/run-summary.sh`, `scripts/autonomous-watcher.sh`, `scripts/flow-host-provision.sh` and `scripts/setup-worktree.sh`. A copy of `autonomous-watcher.sh` is a file write, never an invocation of the deny-listed script.
- `scripts/python/pyproject.toml` and `scripts/python/uv.lock` (new symbolic links).

**Work:**

- [ ] `scripts/python-service.sh` header, comments only, with no code line changed:
  - In the package-table paragraph, replace *"it depends on `graphscene` through an editable path source, so its environment reads `graphscene/src/` in the same checkout"* with: `graphscene` and `devscene-flow-host` are members of the uv workspace the repository-root `pyproject.toml` declares, locked together in the root `uv.lock`, and `devscene-flow-host`'s environment reads `graphscene/src/` in the same checkout.
  - In the `lock` line, say that for a workspace member row it rewrites the root `uv.lock`, and for `docs-retrieval-service` its own.
- [ ] Derive the copy set: run `git diff --name-only origin/dev...HEAD -- cli/templates/scripts`, and keep each printed path whose twin `scripts/<path after cli/templates/scripts/>` exists. For each, bring `scripts/<rel>` byte-identical to `cli/templates/scripts/<rel>`, keeping the target's mode. Use a plain `cp` per file, or, where the profile refuses `cp`, apply the template diff with the Edit tool. List any printed path with no twin in the deviation note rather than creating it.
- [ ] Create the two links: `ln -s ../../pyproject.toml scripts/python/pyproject.toml` and `ln -s ../../uv.lock scripts/python/uv.lock`, then `git add` both. These match the existing `scripts/python/graphscene` → `../../graphscene` form. If the profile refuses `ln`, or `git ls-files -s` does not show mode `120000` for both, return `outcome` `blocker`:

  > maintainer links: in this run copy's root, outside the sandbox, run `ln -s ../../pyproject.toml scripts/python/pyproject.toml`, `ln -s ../../uv.lock scripts/python/uv.lock`, `git add scripts/python/pyproject.toml scripts/python/uv.lock` and `git commit -m "chore: Link the Python workspace root into scripts/python"`; answer with that commit's hash.

  Never write a regular file in their place.

**Verification:**

- `cmp cli/templates/scripts/<rel> scripts/<rel>` prints nothing for every copied path.
- `git ls-files -s scripts/python/pyproject.toml scripts/python/uv.lock` shows mode `120000` for both, and `readlink` prints `../../pyproject.toml` and `../../uv.lock`.
- `git diff --name-only` for this unit lists only the copied scripts, `scripts/python-service.sh` and the two links.
- `bash -n scripts/python-service.sh` passes.

**Deviations from plan:**

- Copy set from `git diff --name-only origin/dev...HEAD -- cli/templates/scripts`: `autonomous-watcher.sh`, `flow-host-provision.sh`, `flow-walker.sh`, `lib/harness-run-lib.sh`, `run-summary.sh`, `setup-worktree.sh`; each has a `scripts/` twin, so none is listed as missing.
- The profile refused every `cp` (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`), so each twin was brought level by applying `git diff --no-index scripts/<rel> cli/templates/scripts/<rel>` with the Edit tool, as the second Work bullet allows. `cmp` over all six then printed nothing, and `git diff --summary` printed no mode change.
- Evidence downgrade: the profile also refused the bare `bash -n scripts/python-service.sh`. That bullet rests instead on `bash scripts/typecheck.sh` → `check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`, whose file set is every `.sh` path `git ls-files --cached --others --exclude-standard` lists (`scripts/check-shell-parse.sh` → step 1), and that set includes `scripts/python-service.sh`.
- First iteration: the profile refused `ln -s ../../pyproject.toml scripts/python/pyproject.toml` with the same message, so the unit returned the third Work bullet's maintainer-links blocker and no regular file was written in their place. Answered (`harness-runs/clarifications/refactor_python_workspace_layout/answer_3.md`): the maintainer created both links and committed them alone as `35c8e9de`. That commit carried none of the script edits, so the second iteration redid them on top of it.
- Second iteration: the third Work bullet is met by `35c8e9de`, not by this unit's diff. `git ls-files -s scripts/python/` shows mode `120000` for `pyproject.toml` and `uv.lock`, and `readlink` prints `../../pyproject.toml` and `../../uv.lock`. So this unit's `git diff --name-only` lists the six copied scripts and `scripts/python-service.sh`, and no links. `cp` was refused again, so the six twins were brought level with the Edit tool. `cmp` printed nothing for each of the six, and `git diff --summary` showed no mode change. `bash -n scripts/python-service.sh` was refused again, so that bullet rests on `bash scripts/typecheck.sh` → `check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`, ending `PASS: typecheck`.
