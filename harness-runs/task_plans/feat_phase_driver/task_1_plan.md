### Task 1 — Write-protect the main checkout's `<scriptsDir>/flows/`

**Goal:** Make the main checkout's `<scriptsDir>/flows/` part of the unattended profile's write-protected set. The graph files there are what the run driver walks and hashes, and the graph and the ledger must stay in step. So a run cannot change its own graph and the recorded hash together. A hosted job loads its graph from its own checkout, so the same entry also makes the `job-surfaces` check refuse a branch whose own commits changed a graph.

**What this task does not do.** It does not compute or compare the hash. That is Tasks 5, 7 and 9 in `devscene-flow-host/`. It does not re-render this repository's own `.claude/settings.autonomous.json`: that file is write-protected for runs, and the story index's **Manual setup required** list owns that step. It changes no graph file.

### Targets

- `cli/src/generators/writeProtection.ts` — one new `directory` entry in `protectedPaths`, and the module header's statement of the set.
- `cli/test/flows-protection.test.mjs` (new) — the suite for this entry.

**Work:**

- [ ] `writeProtection.ts` → `protectedPaths`: push one entry for the main checkout's flows directory.
  - **Shape:** `{ path: outerLoopScriptPath(repoRoot, config, <flows subdir>), kind: 'directory', reason: "the run driver walks and hashes the main checkout's graphs from it, and a run must not change its graph and the ledger's recorded hash together" }`.
  - **Building the path.** Take `<flows subdir>` from the `OUTER_LOOP_SCRIPTS` row whose `subdir` is `'flows'`, through a helper beside `libraryDir()` that throws `internal(…)` when no row carries that subdir. Never type the string `'flows'` a second time: the cli conventions document's *"One string, one producer"* rule.
  - **Where it sits:** directly after the `lib/` entry, so it is grouped with the other outer-loop paths. No sibling-glob entry: a run copy's graphs are not what the driver loads locally. The watcher passes the main checkout's `<scriptsDir>/flows`.
  - **Projections:** `jobSurfacePaths` and `doctor`'s `profile-write-protection` check then pick the entry up with no further change. `copySurfacePaths` is unaffected, because the entry is not under the glob.
- [ ] `writeProtection.ts` module header and the `protectedPaths` doc comment: add the flows directory to *"The set:"* and to the ordered list, with its reason. The header's mirror list does not change, and the reason goes in the header: `hr_run_protected_rel_paths` mirrors `copySurfacePaths` only.
- [ ] `cli/test/flows-protection.test.mjs`: model it on `cli/test/flow-host-protection.test.mjs`. Open the file with the rule it enforces (*"anything that runs outside the sandbox, or that the driver trusts to match the ledger, must not be writable from inside it"*). Cover three cases:
  - (a) after `init` on a throwaway fixture, the profile's `sandbox.filesystem.denyWrite` holds the absolute `<fixture>/scripts/flows`, and `permissions.deny` holds its `fileToolDenyRules` rule;
  - (b) `copySurfacePaths(config)` carries no `scripts/flows` entry;
  - (c) `doctor --job-surfaces=main`, run in a clone whose run branch committed a change to `scripts/flows/task_plan_writing.graph.json`, exits `1` with `FAIL  job-surfaces` and names that path. Use the bare-origin, work and clone layout that suite already uses.
  - **Deviations from plan:** Case (a) names `<fixture>/scripts/flows`, but `init` writes the schema-default `scriptsDir`, `devscene-scripts` (`cli/src/config/model.ts` → `DEFAULTS.scriptsDir`), so the first run failed with `<fixture>/scripts/flows is not in denyWrite`. Cases (a) and (b) now build the directory from the written configuration through `outerLoopScriptsDir(config)` plus `flows`; case (c) builds `scripts/flows/task_plan_writing.graph.json` the same way from its own `scriptsDir: 'scripts'` configuration. The third `**Verification:**` bullet (`jobSurfacePaths` returns `scripts/flows`) rests on case (c) end to end, as the bullet itself allows, not on a direct call.

**Verification:**

- `npm test --workspace cli -- test/flows-protection.test.mjs` passes, with all three cases run.
- The new entry's path comes from the outer-loop table: grep `writeProtection.ts` for a quoted `'flows'` and find none outside the table lookup's comparison.
- `jobSurfacePaths(config)` returns `scripts/flows` for a default configuration. Case (c) exercises this end to end, which is the story index's third `Top risks:` entry.
