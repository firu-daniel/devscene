# Skeptic Review: refactor_python_workspace_layout

## Context

**Branch:** `refactor_python_workspace_layout`. **Date:** 2026-12-15. **Reviewed:** the whole branch diff against `origin/dev...HEAD`: 46 files, +1292/−1271. 31 run-artifact files excluded from the reviewed diff. The diff was read hunk by hunk in five segments:
- the root virtual workspace (`pyproject.toml`, `uv.lock` moved from `devscene-flow-host/`, `graphscene/uv.lock` deleted), `devscene-flow-host`'s `{ workspace = true }` source, `scripts/python-service.sh`, the two `scripts/python/` links and `supply-chain.yml`;
- `cli/src/flowHost/layout.ts` and `stage.ts`, `cli/src/generators/flowHostPackages.ts` and `writeProtection.ts`, and `cli/src/doctor/checks.ts`;
- the shipped shell templates: `harness-run-lib.sh` → `THE FLOW HOST'S ENVIRONMENT`, `flow-walker.sh`, `run-summary.sh`, `autonomous-watcher.sh` → `planning_driver_ready`, `setup-worktree.sh` and `flow-host-provision.sh`;
- the `cli/test/` suites;
- `devscene-flow-host/tests/test_graphscene_dependency.py` and the documents.

**De-duplicated against:** `harness-runs/code_reviews/refactor_python_workspace_layout_code_review.md` and `harness-runs/architecture_branch_reviews/refactor_python_workspace_layout_arch_review.md`. Neither has a finding. No business-parity review exists, because `phases.parity` is `false`. Check 2's parity leg is therefore inert. The task plans record no `**Assumption:**` line.

**Adversarial checks, all verified first-hand:**
- **Check 1, wiring.** Every new symbol has a live reader:
  - `FLOW_HOST_WORKSPACE_FILES` is read by `stage.ts`, `flowHostPackages.ts` → `shippedFiles`, `writeProtection.ts` → `protectedPaths` and `doctor/checks.ts` → `FLOW_HOST_CHECK`.
  - `HR_FLOW_HOST_PACKAGES` is read by `hr_flow_host_provision` and `hr_flow_host_exec`'s `PYTHONPATH` loop.
  - `HR_FLOW_HOST_WORKSPACE_FILES` is read by `hr_flow_host_provision` and `hr_flow_host_missing`.
  - The status 2 of `hr_flow_host_missing` is branched on by `flow-walker.sh`, `run-summary.sh` and `planning_driver_ready`.
  - `plantFlowHostWorkspace` is used by four suites.
  - `git grep` finds no surviving reader of `FLOW_HOST_PROJECT`, `flowHostProjectDir`, `HR_FLOW_HOST_PROJECT` or `HR_FLOW_HOST_GRAPHSCENE`.
- **Check 1, the "one list" claim.** The list is not only nominally the source. `cli/test/python-packages-staged.test.mjs` holds the root `[tool.uv.workspace] members` equal to `FLOW_HOST_PACKAGES` in order, and `uv.lock`'s `[manifest] members` equal to it as a set. `cli/test/flow-host-provision.test.mjs` holds the shell mirror equal.
- **Check 2, runtime address.** Composed by hand:
  - `hr_flow_host_exec` runs `uv run --frozen --no-sync --no-cache --project <scripts>/python` with `PYTHONPATH=<py>/graphscene/src:<py>/devscene-flow-host/src`.
  - The root lock records the members as `editable = "graphscene"` / `"devscene-flow-host"`, the same relative paths under an adopter's `<scriptsDir>/python/`.
  - `docs-retrieval-service` sits under the new workspace root but is in `exclude`, so its own `uv` commands stay standalone.
- **Check 3, cited authorizations.**
  - The single lock and the member-lock deletions trace to the task prompt → `## Decided` and `## Done when`.
  - The architecture review's incidental lead is closed by the story plan's ship order, which puts Task 4 after Task 5.
- **Check 5, runtime.** An adopter set up before this branch gets a named route at every entry point:
  - `doctor` lists the missing root files and names `init --upgrade`.
  - Provisioning names a missing workspace file or member.
  - The walker, the run summary and the planning driver map status 2 to `npx devscene init --upgrade`.

  `init` without `--upgrade` writes the absent root files under `create-if-absent`, which also re-runs provisioning.

**Confirmations not executed** (`probe_route.md` → `## A confirmation you did not execute`). Running `uv` was refused here: the tool layer denied the probe `uv lock --check --offline --project scripts/python`. So the following rest on reading the code and uv's documented behaviour alone:
- `uv lock --check --offline` accepts a current lock without network, both on an adopter's copied workspace and through this repository's file-symlinked `scripts/python/pyproject.toml`.
- `uv sync --frozen --all-packages --no-dev --no-editable` on the virtual root installs all three console scripts.

`cli/test/flow-host-console-scripts.test.mjs` runs the three scripts through `hr_flow_host_exec` against this checkout's borrowed environment. That environment was built by the earlier, pre-workspace provisioning (its `.venv` predates the root-file links), so the suite proves the launcher, not the new sync. Task 9 planned this, and the story plan names the maintainer's post-merge re-provisioning as the evidence. Without a probe there is no proof of a defect, so neither point is a finding.

**Headline:** no net-new finding.

## Phase 2 Readiness — Ordered Fix List

No findings.
