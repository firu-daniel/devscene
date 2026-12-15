### Task 8 — Write-protect and grade the workspace root files as doctor and the profile grade the packages

**Goal:** The two places that treat a shipped package specially when it is a link also cover the workspace root files `cli/src/flowHost/layout.ts` → `FLOW_HOST_WORKSPACE_FILES` names (`pyproject.toml`, `uv.lock`):

- `cli/src/generators/writeProtection.ts` write-protects each package link's target;
- `cli/src/doctor/checks.ts` → `FLOW_HOST_CHECK` picks the `npm run build` remedy when the tree is links.

Move the two suites that test them onto the workspace layout too. In the harness's own repository, `<scriptsDir>/python/pyproject.toml` and `uv.lock` are links to the repository root's files, which Task 11 creates. Provisioning reads them outside the sandbox, as it reads the package links' targets.

**Depends on:**

- **Task 5.** It added `FLOW_HOST_WORKSPACE_FILES: readonly string[] = ['pyproject.toml', 'uv.lock']` to `layout.ts`. Those files are shipped at the root of `flowHostDir(config)`, beside one directory per `FLOW_HOST_PACKAGES` name. Task 5 also removed `FLOW_HOST_PROJECT` and `flowHostProjectDir`, so this task's two suites fail to load until it moves them. Shipped-file drift is graded by `cli/src/generators/flowHostPackages.ts` → `flowHostPackageDrift`, whose shipped set now starts with the root files. A tree set up before this branch is therefore reported `missing:` for them with the `init --upgrade` remedy, with no change to `checks.ts`.
- **Task 7.** It added `cli/test/helpers/fixture.mjs` → `plantFlowHostWorkspace(scriptsDirAbs, { content })`, which plants the workspace files and each member's `pyproject.toml` under `<scriptsDirAbs>/python/`.

**Where this layer stops.** Only the two link-aware loops change, plus their two suites. The self-adopted links themselves are Task 11's.

### Targets

- `cli/src/generators/writeProtection.ts` — the link-target loop.
- `cli/src/doctor/checks.ts` — `FLOW_HOST_CHECK`'s `linked` test and its doc comment.
- `cli/test/flow-host-protection.test.mjs`, `cli/test/doctor-flow-host.test.mjs`.

**Work:**

- [ ] `writeProtection.ts`: loop over `[...FLOW_HOST_WORKSPACE_FILES, ...FLOW_HOST_PACKAGES]`, in that order, under `flowHostDir(config)`.
  - A file entry whose path is a symbolic link resolving with `realpathSync` adds its target with `kind: 'file'`. Its reason takes the packages' form: *"the main checkout's `<name>`, which `<flowHostDir>/<name>` links to, is read outside the sandbox when the flow walker's environment is provisioned"*.
  - A package entry keeps `kind: 'directory'` and its current reason.
  - A missing or dangling link is skipped, as today.
  - Update the comment above the loop to name both kinds.
- [ ] `checks.ts` → `FLOW_HOST_CHECK`: `linked` is true when any of the same combined names is a symbolic link under `flowHostDir(config)`. Change the check's doc comment from *"where the packages are links"* to *"where the packages or the workspace root files are links"*. Leave messages and grading unchanged.
- [ ] `flow-host-protection.test.mjs`:
  - Replace the `flowHostProjectDir` import and its *"a shipped file to change"* path with `` `${flowHostDir(config)}/devscene-flow-host/pyproject.toml` ``.
  - Add a case in which `<scriptsDir>/python/pyproject.toml` is a link to a file outside that directory. Assert the rendered profile write-protects the link's resolved target as a file, alongside the existing package-link case.
- [ ] `doctor-flow-host.test.mjs`:
  - Make the same replacement for its `flowHostProjectDir` use.
  - Add a case for a fixture whose `<scriptsDir>/python/pyproject.toml` and `uv.lock` are deleted after `init`. The `flow-host` warning lists both as `missing:`, with the `init --upgrade` remedy. That is what a checkout set up before this branch sees.
  - Add a case in which only `<scriptsDir>/python/uv.lock` is a link, with its bytes differing from the staged file. The remedy is the `npm run build` one.

**Verification:**

- `npm test --workspace cli -- test/flow-host-protection.test.mjs` passes.
- `npm test --workspace cli -- test/doctor-flow-host.test.mjs` passes.
- The tree guards registered over `cli/src/**/*.ts` and `cli/test/**/*.mjs` run as `## The test-run rule` point 7 requires.
- `git grep -n -E 'FLOW_HOST_PROJECT|flowHostProjectDir' -- cli` finds only `flow-walker-hand-off.test.mjs`'s unrelated `DEVSCENE_FLOW_HOST_PROJECT` environment key.

**Deviations from plan:**

- **Assumption:** "the rendered profile write-protects the link's resolved target" is asserted by applying `applyWriteProtection` to the profile `init` wrote, after the link is planted, rather than re-running `init` (which would rewrite `<scriptsDir>/python/` and replace the link). The case asserts the target in `sandbox.filesystem.denyWrite` and its file-form `Edit(/…)` rule in `permissions.deny`, plus a `kind: 'file'` `protectedPaths` entry. Reversible: the test alone changes.
- `writeProtection.ts`'s module header sentence on linked packages was widened to name workspace root files too, so the header still states what the loop does.
