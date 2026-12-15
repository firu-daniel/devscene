### Task 4 — Delete graphscene's own uv.lock

**Goal:** Remove `graphscene/uv.lock`. Inside the workspace every `uv` command on `graphscene`, `bash scripts/python-service.sh --package graphscene …` included, resolves against the repository-root `uv.lock`. A member's own lock is a second, dead copy that nothing keeps current.

**Depends on:**

- **Task 5**, which ships before this task. It made `cli/src/flowHost/stage.ts` → `stagePythonPackages` require only each member's `pyproject.toml` and `src` (`uv.lock` is gone from `REQUIRED_PATHS`) and stage the workspace root's `pyproject.toml` and `uv.lock` instead of a member lock. So `npm run build`'s staging step, and with it `commands.typecheck`, no longer needs `graphscene/uv.lock`, and deleting it breaks no build.
- **Task 3**, which put the root `uv.lock` on the branch. That lock lists `graphscene` as a workspace member and pins its dependency group `dev` (`ruff`, `mypy`, `pytest`, `types-jsonschema`, `import-linter`) together with its runtime dependencies `jsonschema>=4.26` and `referencing>=0.37`. Before deleting anything, confirm that `git show HEAD:uv.lock` exists and its `[manifest]` `members` names `graphscene`. If it does not, return `outcome` `blocker` naming Task 3 as not landed, and delete nothing.

**Where this layer stops.** One deletion, and no other change.

- `graphscene/pyproject.toml` is unchanged: its dependencies and dev group stay declared there and are locked at the root.
- `graphscene/README.md` names no lock file, and this task leaves it unchanged.
- The conventions document `.claude/context/graphscene.md` names `graphscene/uv.lock` twice. It is not a target here: that falsified rule is recorded as story-level corpus staleness for a supervised edit.

No implementer locks or syncs any Python environment. Those steps run outside the sandbox (`.claude/context/conventions.md` → `## The stack, in the words the rules below use`).

### Targets

- `graphscene/uv.lock` — deleted.

**Work:**

- [ ] Delete `graphscene/uv.lock` with `git rm graphscene/uv.lock`.
  - **Deviations from plan:** Deleted with a plain `rm graphscene/uv.lock`, not `git rm`: the layer-implementer contract forbids `git rm` and leaves staging to the commit step. Before deleting, confirmed `git show HEAD:uv.lock` `[manifest] members` names `graphscene` and `cli/src/flowHost/stage.ts` → `REQUIRED_PATHS` is `['pyproject.toml', 'src']`. The first verification bullet (`git ls-files graphscene/uv.lock` prints nothing) only holds once the commit step has staged the deletion. Before staging, `git status --short graphscene/` shows ` D graphscene/uv.lock`. If the run's permission profile refuses the command, return `outcome` `blocker`. Quote the refusal, and name the maintainer's command and where to run it: in this run copy's root, `git rm graphscene/uv.lock`, then `git commit -m "chore: Drop graphscene's own lock"`, answering with the commit hash.

**Verification:**

- `git ls-files graphscene/uv.lock` prints nothing.
- The tree guard over `graphscene/**` paths that `devscene.config.json` → `treeGuards` registers, `tests/test_layers.py` for `graphscene/pyproject.toml` and `graphscene/src/graphscene/**`, does not cover `graphscene/uv.lock`, so no guard run is owed. Do not run the `graphscene` suite for this unit: it creates and edits no test file (`unit_loop_core.md` → `## The test-run rule`).
