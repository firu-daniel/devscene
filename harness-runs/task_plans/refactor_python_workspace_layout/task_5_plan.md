### Task 5 — Stage and ship the workspace root files beside the members, read from the package list

**Goal:** Make `dist/python/` carry the workspace root, and so make `<scriptsDir>/python/` in an adopting repository carry it too:

```
<root>/pyproject.toml, <root>/uv.lock
<root>/<pkg>/pyproject.toml, <root>/<pkg>/src/** for each pkg of FLOW_HOST_PACKAGES
```

Members no longer ship a `uv.lock`. Staging and copying read `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` and a new `FLOW_HOST_WORKSPACE_FILES`, and nothing else names a package or a root file.

**Depends on:**

- **Task 1.** It wrote the repository-root `pyproject.toml` with `[tool.uv.workspace] members = ["graphscene", "devscene-flow-host"]`, in `FLOW_HOST_PACKAGES`'s order.
- **Task 3.** It committed the repository-root `uv.lock`, whose `[manifest] members` names both packages.
- Neither member lock is deleted yet: `graphscene/uv.lock` goes in Task 4 and `devscene-flow-host/uv.lock` in Task 10, both shipping after this task. This task stops staging and shipping a member `uv.lock` whether the file exists or not, and that is what lets those deletions leave `npm run build` green.

**This task owns every edit `cli/src/flowHost/layout.ts` takes on this branch**, so no later task touches it. That includes removing `FLOW_HOST_PROJECT` and `flowHostProjectDir`, which name the project the environment used to be synced from. Once the workspace exists, no such project does. It also includes the `MIRRORS.` paragraph's statement of the shell lists `HR_FLOW_HOST_PACKAGES` and `HR_FLOW_HOST_WORKSPACE_FILES`, which Task 6 creates next.

**Where this layer stops.** This task changes what is staged and copied, and the layout module. It does not change:

- how the environment is synced, or the shell library, which are **Task 6's**;
- the suites that still import `FLOW_HOST_PROJECT` or `flowHostProjectDir`. Those suites fail to load from this commit until their owner moves them, and the gap is expected, not a defect:
  - `flow-host-provision` is **Task 6's**;
  - `setup-worktree-flow-host`, `init-provision-python`, `create-worktree`, `setup-worktree-checkout-sparse` and `setup-worktree-clone-target` are **Task 7's**;
  - `doctor-flow-host` and `flow-host-protection` are **Task 8's**;
- write protection and `doctor`'s linked-tree remedy, which are **Task 8's**;
- the third-package proof, which is **Task 9's**.

`doctor`'s `flow-host` check grades drift through `flowHostPackageDrift`, which reads this generator's shipped set. So once this task lands, a checkout set up before this branch is reported as `missing: <scriptsDir>/python/pyproject.toml, <scriptsDir>/python/uv.lock`, with its existing `init --upgrade` remedy, without any edit to `cli/src/doctor/`.

### Targets

- `cli/src/flowHost/layout.ts` — `FLOW_HOST_WORKSPACE_FILES` (new), `isShippedPythonFile`, the module header and its `MIRRORS.` paragraph, and the removal of `FLOW_HOST_PROJECT` and `flowHostProjectDir`.
- `cli/src/flowHost/stage.ts` — stage the root files, take an optional package list.
- `cli/src/generators/flowHostPackages.ts` — ship the root files first, then the members.
- `cli/test/python-packages-staged.test.mjs` — the staged set, the root files included.
- `cli/test/flow-host-packages.test.mjs` — `init` writes the root files too.
- `cli/templates/README.md` and `cli/README.md` — the one sentence in each naming what `dist/python/` is staged from.

**Work:**

- [ ] `layout.ts`:
  - Add `export const FLOW_HOST_WORKSPACE_FILES: readonly string[] = ['pyproject.toml', 'uv.lock'];`, documented as the workspace root's files: staged from the workspace root's same-named files and shipped at the root of `<scriptsDir>/python/`, beside the members.
  - Narrow `isShippedPythonFile` to a member file: `pyproject.toml` and every file under `FLOW_HOST_SOURCE_DIRNAME` except `__pycache__` contents and `*.pyc`. It no longer admits `uv.lock`, because a member keeps no lock.
  - Re-document `FLOW_HOST_PACKAGES` as *"every member of the shipped workspace, in order; the root `pyproject.toml`'s `[tool.uv.workspace] members` lists the same names in the same order"*.
  - Extend the header's single-owner sentence to name the root files.
  - Delete `FLOW_HOST_PROJECT` and `flowHostProjectDir`. No module under `cli/src` imports either (`git grep -n -E 'FLOW_HOST_PROJECT|flowHostProjectDir' -- cli/src` finds only `layout.ts`).
  - Rewrite the `MIRRORS.` paragraph. The shell mirror in `cli/templates/scripts/lib/harness-run-lib.sh` → `THE FLOW HOST'S ENVIRONMENT` is `HR_FLOW_HOST_DIRNAME`, `HR_FLOW_HOST_PACKAGES` (the mirror of `FLOW_HOST_PACKAGES`, space-separated in order), `HR_FLOW_HOST_WORKSPACE_FILES` (the mirror of `FLOW_HOST_WORKSPACE_FILES`, space-separated in order), `HR_FLOW_HOST_ENV_DIRNAME` and `HR_FLOW_HOST_SOURCE_DIRNAME`. A package or root file added here is an edit there, and `cli/test/flow-host-provision.test.mjs` holds the two equal.
- [ ] `stage.ts`: `stagePythonPackages({ workspaceRoot, outDir, packages = FLOW_HOST_PACKAGES })`.
  - First stage each file of `FLOW_HOST_WORKSPACE_FILES` from `workspaceRoot` to `outDir`, byte for byte, throwing through `internal()` with the path when one is missing.
  - Then, for each name in `packages`, require that member's `pyproject.toml` and `src` (drop `uv.lock` from `REQUIRED_PATHS`), remove the staged copy, and copy the member files `isShippedPythonFile` admits.
  - Return the staged paths with the root files first. The `packages` parameter exists so a test can stage a planted workspace of any size, which Task 9 relies on. The main-module call passes none.
  - Update the header's rule sentence to *"For the workspace root's files and each of `packages` (default `FLOW_HOST_PACKAGES`)…"*.
- [ ] `flowHostPackages.ts`:
  - `shippedFiles()` yields the `FLOW_HOST_WORKSPACE_FILES` entries first, as root-relative paths read from `stagedPythonDir()`, each required to exist as a regular file or thrown through `internal()`. Then it yields the members in `FLOW_HOST_PACKAGES` order, as today.
  - In `enqueueFlowHostPackages`, a root file's directory is `.`. Do not `ensure` it again, because the base directory is already enqueued.
  - `flowHostPackageDrift` needs no logic change, since it walks `shippedFiles()`.
  - Update the header to name the root files.
- [ ] The two suites.
  - `flow-host-packages.test.mjs`: in the `init writes the shipped packages byte for byte under ${label}, and a second init changes nothing` case, which already runs under both the default and a relocated `scriptsDir`, extend the asserted list with each `FLOW_HOST_WORKSPACE_FILES` entry, imported from `../dist/flowHost/layout.js` and not retyped. Each must exist under `<scriptsDir>/python/` and equal `cli/dist/python/<file>` byte for byte, so the existing `snapshotTree` idempotence assertion runs over a tree known to contain them. Bring the header's rule sentence to name the root files.
  - `python-packages-staged.test.mjs`:
    - Every `cli/dist/python/<file>` for each `FLOW_HOST_WORKSPACE_FILES` entry equals the tracked repository-root file byte for byte. Use `git ls-files` as the suite already does for the members.
    - A member's staged set no longer contains `uv.lock`.
    - The planted-tree case plants root `pyproject.toml` and `uv.lock` and asserts they are staged. A planted member `uv.lock` is **not** staged.
    - Add a case that the repository-root `pyproject.toml` → `[tool.uv.workspace] members` lists exactly `FLOW_HOST_PACKAGES`, in order, and that `uv.lock`'s `[manifest] members` names exactly the same set. Read each with a narrow line-anchored parse of the one array, stated as the reason in the header, because the suite takes no TOML dependency (`.claude/context/conventions.md` → `## The stack`, second bullet). Fail naming the file and the two lists.
    - Rewrite the header's rule to cover the root files.
- [ ] Two READMEs, one sentence each, changing no other sentence:
  - `cli/templates/README.md`, the sentence *"which the build stages from the repository root's `graphscene/` and `devscene-flow-host/`"*;
  - `cli/README.md`, the sentence *"The build also stages the repository root's `graphscene/` and `devscene-flow-host/` Python packages into `dist/python/`"*.

  In both, name the root `pyproject.toml` and `uv.lock`, the workspace's manifest and its one lock, as staged too. Drop any claim that the stage set is the two directories alone.

**Verification:**

- `npm test --workspace cli -- test/python-packages-staged.test.mjs` passes. It is the registered tree guard over `cli/src/flowHost/**`, so it is this unit's own file and its guard run at once.
- `npm test --workspace cli -- test/flow-host-packages.test.mjs` passes. It is a file this task edits, and it proves `init` writes every `FLOW_HOST_WORKSPACE_FILES` entry byte for byte under both `scriptsDir` values and that a second `init` changes nothing.
- `git grep -n "'uv.lock'" -- cli/src` finds only `layout.ts` → `FLOW_HOST_WORKSPACE_FILES`.

**Deviations from plan:**

- **Assumption:** `python-packages-staged.test.mjs` → `npm pack lists the staged Python files` asserted `dist/python/devscene-flow-host/uv.lock`, which this task stops staging; the plan's work list does not name that case. Its expected list now carries `dist/python/<file>` for each `FLOW_HOST_WORKSPACE_FILES` entry in place of the member lock. Reversible: one list in one test case.
