# Architecture review — refactor_python_workspace_layout

## Context

Branch `refactor_python_workspace_layout`, reviewed 2026-12-15 against `origin/dev...HEAD` (46 files, +1292/−1271). 28 run-artifact files excluded from the reviewed diff. The diff was split into five segments and each was graded against the conventions document of the layer it lands in (`.claude/context/conventions.md`, `.claude/context/cli.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/graphscene.md`), plus the lessons ledger. The segments were: the root workspace manifest and lock, the `scripts/` copies and links, and the supply-chain workflow (`general`); `cli/src/flowHost/`, `cli/src/generators/` and `cli/src/doctor/checks.ts` (`cli`); the shipped shell templates under `cli/templates/scripts/` (`cli`); the `cli/test/` suites (`cli`); and `devscene-flow-host/pyproject.toml`, its README and `tests/test_graphscene_dependency.py` (`devscene-flow-host`), with the deletion of `graphscene/uv.lock` (`graphscene`).

Headline: the layering holds, and no finding is raised.
- Every new name of the shipped layout (`FLOW_HOST_WORKSPACE_FILES`) is declared once, in its owner `cli/src/flowHost/layout.ts`. Staging, the `init` generator, write protection and `doctor` all import it.
- The shell mirror (`HR_FLOW_HOST_PACKAGES`, `HR_FLOW_HOST_WORKSPACE_FILES`) is declared in the owner's `MIRRORS.` header and in the library's `MIRROR OF` block.
- `stage.ts` stays the one producer of `dist/python/`. The generator still writes only through the write plan.
- The root `pyproject.toml` is in `general`, which owns the workspace manifest.
- The self-adopted `scripts/` copies are byte-identical to their templates.
- `devscene-flow-host` still reaches `graphscene` only as a declared dependency, now a `{ workspace = true }` source.
- The tests write fixtures only under the system temp directory, and the new suites open with their rule.

The single shared lock and the deletion of the members' own locks are authorized by the task prompt (`## Done when`). They make the lock statements in `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md` and `.claude/context/graphscene.md` stale. The run already routes that staleness as `stale-rule` entries for a supervised edit (`harness-runs/improvement_observations/refactor_python_workspace_layout.md`), which is how an implementing run must handle it, so it is not a finding here.

## Phase 2 Readiness — Ordered Fix List

No findings.
