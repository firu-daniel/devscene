### Task 10 — Hold the root lock to every member's dependencies and drop devscene-flow-host's own lock

**Goal:** Delete `devscene-flow-host/uv.lock`, and turn `devscene-flow-host/tests/test_graphscene_dependency.py` into the test that the workspace's one lock follows its members. The root `uv.lock` is the lock the build stages and ships. The test asserts two things:

- the lock resolves `graphscene` from the workspace member;
- for every member the root `pyproject.toml` lists, the lock records exactly the runtime dependencies, and their version specifiers, that member's `pyproject.toml` declares.

A change to `graphscene`'s dependencies that the lock does not follow then fails here with the re-lock command, as the old lock test did. Bring this package's `README.md` level with the workspace.

**Depends on:**

- **Task 1.** It wrote the repository-root `pyproject.toml`: `[tool.uv.workspace] members = ["graphscene", "devscene-flow-host"]`, `exclude = ["docs-retrieval-service"]`, and no `[project]`.
- **Task 2.** It set `devscene-flow-host/pyproject.toml` → `[tool.uv.sources] graphscene = { workspace = true }`.
- **Task 3.** It put the root `uv.lock` on the branch, written by the maintainer's `uv lock`. The `source` value that lock gives each member's `[[package]]` entry is expected to be `{ editable = "<member directory>" }`. Confirm the exact form by reading `git show HEAD:uv.lock` before writing the test, write the expected values from that reading and never from a test run's output, and record any other form under `**Deviations from plan:**`.
- **Task 6.** `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_flow_host_exec` now runs:

  ```
  UV_PROJECT_ENVIRONMENT=<py>/.venv PYTHONPATH=<py>/<pkg>/src:… (each pkg of HR_FLOW_HOST_PACKAGES, in order) PYTHONDONTWRITEBYTECODE=1 uv run --frozen --no-sync --no-cache --project <py> <script> …
  ```

  `hr_flow_host_provision` checks the lock with `uv lock --check --offline --project <py>`, then syncs with `uv sync --frozen --all-packages --no-dev --no-editable --project <py>`. Here `<py>` = `<scriptsDir>/python`, the workspace root.

**Where this layer stops.** This package's tree only. The conventions documents `.claude/context/devscene-flow-host.md` and `.claude/context/conventions.md` state the old lock route. They are never a target here: they are recorded as story-level corpus staleness for a supervised edit. The heading `## The lock follows GraphScene` is cited from both conventions documents, so its text stays byte-identical and only its body changes (`.claude/context/plugin.md` → `## Citation`, *"A cited heading is therefore a wire"*). No implementer locks or syncs: re-locking is the maintainer's command below, run outside the sandbox.

### Targets

- `devscene-flow-host/uv.lock` — deleted.
- `devscene-flow-host/tests/test_graphscene_dependency.py`.
- `devscene-flow-host/README.md` — the **Who reads this:** line, `## What it may depend on`'s `graphscene` bullet, `## The command line`'s adopting-repository paragraph and hand-off line, and `## The lock follows GraphScene`'s body.

**Work:**

- [ ] Delete `devscene-flow-host/uv.lock` with `git rm devscene-flow-host/uv.lock`. If the profile refuses it, return `outcome` `blocker`. Quote the refusal and name the maintainer's command and place: in this run copy's root, `git rm devscene-flow-host/uv.lock`, then `git commit -m "chore: Drop devscene-flow-host's own lock"`, answering with the hash.
- [ ] `test_graphscene_dependency.py`:
  - `_LOCK` and `_WORKSPACE` are the checkout root's `uv.lock` and `pyproject.toml`. `_RELOCK` stays `bash scripts/python-service.sh --package devscene-flow-host lock`, which locks the whole workspace.
  - Keep `test_graphscene_imports_from_this_checkouts_sibling` unchanged.
  - The manifest test asserts `sources["graphscene"] == {"workspace": True}`.
  - The graphscene-entry test asserts the one `graphscene` entry's `source` is the member form read from `HEAD`'s `uv.lock`.
  - Add `test_the_lock_records_every_members_declared_dependencies`. For each name in `_WORKSPACE` → `[tool.uv.workspace] members`, read `<checkout>/<member>/pyproject.toml` → `[project] name` and `dependencies`. Assert the lock entry of that name has `metadata.requires-dist` equal to the declared set, compared as `(dependency_name, specifier set)` through `requirement_names.dependency_name` and the existing `_specifier_set`. The failure message names the member and `_RELOCK`.
  - Rewrite the module docstring's rule to *"the workspace's one lock follows every member"*, keeping a *"Deliberately not covered"* list.
- [ ] README **Who reads this:** — replace *"how its lock follows GraphScene's"* with *"how the workspace lock follows its members"*.
- [ ] README `## What it may depend on` — rewrite the `graphscene` bullet: *"`graphscene` is a workspace member (`pyproject.toml` → `[tool.uv.sources]`, `{ workspace = true }`; the repository root's `pyproject.toml` declares the workspace), so one lock and one sync cover both packages, this package's environment imports the checkout's current `graphscene/src/graphscene/`, and no release is needed."*
- [ ] README `## The command line` — state that in an adopting repository the environment is synced from the workspace `<scriptsDir>/python`, every member into `<scriptsDir>/python/.venv`, and replace the hand-off line with Task 6's line above, `PYTHONPATH` written as one `<scriptsDir>/python/<pkg>/src` per shipped package. `## The lock follows GraphScene`'s body says:
  - the repository root's `uv.lock` is the one lock, staged into `dist/python/` and shipped;
  - a change to any member's `[project] dependencies` re-locks it with the command in a fenced block of its own (`harness-runs/lessons.md` → `## Adopter-facing documentation`, the fenced-block lesson);
  - `tests/test_graphscene_dependency.py` fails until it is done;
  - provisioning refuses a lock that no longer matches.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_graphscene_dependency.py` passes. Where the copy's environment is unprovisioned it exits `3`: record that as an evidence downgrade quoting the line, and never provision to clear it.
- `git ls-files devscene-flow-host/uv.lock` prints nothing.
- `git grep -n -E '\.\./graphscene|path source|path dependency' -- devscene-flow-host` finds nothing.

**Deviations from plan:**

- The lock was deleted with a plain `rm devscene-flow-host/uv.lock`, not `git rm`: the implementer contract forbids `git rm` and leaves staging to the commit step. `git ls-files devscene-flow-host/uv.lock` therefore still prints the path until that step stages the deletion; `git status --short` shows ` D devscene-flow-host/uv.lock`.
- `HEAD:uv.lock` gives the `graphscene` entry `source = { editable = "graphscene" }`, the expected member form; the test asserts that literal.
- The manifest test was renamed to `test_the_manifest_sources_graphscene_from_the_workspace` and the graphscene-entry test to `test_the_lock_resolves_graphscene_from_the_workspace_member`, since their old names stated the path source; the dependency comparison moved out of the latter into `test_the_lock_records_every_members_declared_dependencies`.
- The hand-off line's `PYTHONPATH` order is `graphscene` then `devscene-flow-host`, matching `harness-run-lib.sh` → `HR_FLOW_HOST_PACKAGES`.
