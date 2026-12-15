# Code Review: refactor_python_workspace_layout

## Context

**Branch:** `refactor_python_workspace_layout`
**Date:** 2026-12-15
**Reviewed:** the whole branch diff against `origin/dev`. That is the local remote-tracking ref: `git fetch` could not reach the remote from the sandbox, so the ref is as last fetched. The diff covers 46 files across the `general`, `devscene-flow-host`, `graphscene` and `cli` layers:
- the repository-root virtual uv workspace (`pyproject.toml` with `[tool.uv.workspace]` and the root `uv.lock`, moved from `devscene-flow-host/uv.lock`), with `graphscene/uv.lock` deleted;
- `devscene-flow-host` sourcing `graphscene` as `{ workspace = true }`;
- the staging, copying, write-protection and `doctor` grading of the workspace root files, all read from `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` / `FLOW_HOST_WORKSPACE_FILES`;
- the shell mirror `HR_FLOW_HOST_PACKAGES` / `HR_FLOW_HOST_WORKSPACE_FILES` in `harness-run-lib.sh`, with `hr_flow_host_provision`'s lock check and `--all-packages` sync, and `hr_flow_host_missing`'s status 2 for an incomplete workspace answered with `npx devscene init --upgrade` by `flow-walker.sh`, `run-summary.sh` and the watcher's planning-driver check;
- the self-adopted `scripts/` copies (byte-identical to their templates) and the two new `scripts/python/` links;
- the `supply-chain.yml` audit of the root lock;
- the documentation in `docs/` and the two READMEs;
- the tests that ship with all of the above.

29 run-artifact files excluded from the reviewed diff.

Headline conclusions:
- **Tests.** The suites the touched layers' conventions documents require are present:
  - `cli/test/python-workspace-list.test.mjs` shows a third listed package staged, provisioned and importable with no edit except the list.
  - `cli/test/flow-host-console-scripts.test.mjs` runs all three console scripts through `hr_flow_host_exec`. It borrows this checkout's environment, as Task 9 planned, and skips where that environment was never built.
  - The incomplete-workspace refusals are asserted in `flow-host-provision.test.mjs`, `setup-worktree-flow-host.test.mjs` and `watcher-planning-driver.test.mjs`.
  - `devscene-flow-host/tests/test_graphscene_dependency.py` holds the root lock to every member's declared dependencies.

  This review runs no suite, so whether these pass is for the Run gates phase to establish. Neither new `cli` suite reads a tree of files as text, so neither owes a `treeGuards` entry.
- **Pass 0 sweep.** `review-sweep.sh` exited `1` with 2 hits, `Filesystem mutation outside its owner` at `cli/src/flowHost/stage.ts` (`mkdirSync`, `copyFileSync` in the new workspace-root loop of `stagePythonPackages`). Neither became a finding. That module is the build-time stager, and both its own header (*"It writes outside `cli/src/core/writer.ts` because what it writes is this package's own build output"*) and `.claude/context/conventions.md` → `### Where a new responsibility goes` name it as the one build-time exception.
- **Caller check.** Every new exported symbol has a caller outside its defining file: `FLOW_HOST_WORKSPACE_FILES` is used by `stage.ts`, `flowHostPackages.ts`, `writeProtection.ts` and `doctor/checks.ts`. The removed `FLOW_HOST_PROJECT`, `flowHostProjectDir`, `HR_FLOW_HOST_PROJECT` and `HR_FLOW_HOST_GRAPHSCENE` have no surviving reader.
- **Planning-round lead.** The architecture review's incidental lead (Task 4 deleting `graphscene/uv.lock` before Task 5 stops requiring it) is closed: the story plan ships Task 4 after Task 5.
- **Parity.** `phases.parity` is `false`, so no parity cross-check ran.

Layers with no finding, and the checks of their conventions documents that came back clean:
- **cli** — the layout module stays the one owner of every shipped-layout name, and its `MIRRORS.` header declares the new shell mirror. Generators plan and never write: `flowHostPackages.ts` enqueues the root files through the write plan. Module headers were amended with their rules. The self-adopted skip is unchanged. Write protection covers a linked root file as a `file`.
- **devscene-flow-host** — `[tool.uv.sources]` still keeps tooling in the `dev` group. The test header states its rule. The re-lock command named in the assertion message still re-locks the workspace.
- **graphscene** — the only change is the deletion of `graphscene/uv.lock`; nothing under `graphscene/src/graphscene/` changed.
- **general** — `docs-retrieval-service` is excluded from the workspace and keeps its own lock. `scripts/python-service.sh`'s package table is unchanged. Every gate leg still runs through `uv run --frozen --no-sync`. Each documentation change names who it is for.

---

## Phase 2 Readiness — Ordered Fix List

No findings.
