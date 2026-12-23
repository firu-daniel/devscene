# Architecture review — chore_run_gates_git_and_parallel_tests

## Context

Branch `chore_run_gates_git_and_parallel_tests`, reviewed 2026-12-23 against `origin/dev`: 10 changed files in the `general` layer (`scripts/run-gates.sh`, `scripts/python-service.sh`, the new `scripts/lib/gate-git-lib.sh`, `docs/development.md`, `uv.lock`), the `cli` layer (three suites under `cli/test/`) and the `devscene-flow-host` layer (`README.md`, `pyproject.toml`). 16 run-artifact files excluded from the reviewed diff. The architecture holds. The `git` lookup has its own sourced library, which sets no shell options and stays out of `cli/templates/`. The parallel run goes through the one Python toolchain runner and its closed package table. `pytest-xdist` is in the `dev` dependency group, not in `[project] dependencies`, and the root `uv.lock` carries it. The new behaviour has suites under `cli/test/`; they read fixed files rather than a tree, so they owe no `treeGuards` entry. No import crosses a layer boundary. This review read the diff and ran no test.

## Phase 2 Readiness — Ordered Fix List

No findings.
