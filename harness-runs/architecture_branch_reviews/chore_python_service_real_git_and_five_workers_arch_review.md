# Architecture review — chore_python_service_real_git_and_five_workers

## Context

Branch `chore_python_service_real_git_and_five_workers`, reviewed 2026-12-24 against `origin/dev`. The review covers the 8 changed files outside the run artifacts: `scripts/lib/gate-git-lib.sh`, `scripts/python-service.sh`, `scripts/run-gates.sh`, `docs/development.md`, `devscene-flow-host/README.md` and three suites under `cli/test/`. 14 run-artifact files excluded from the reviewed diff. The branch respects the declared layering. The lookup of the real `git` keeps its one home in `scripts/lib/gate-git-lib.sh`, and both `scripts/run-gates.sh` and `scripts/python-service.sh` source it instead of holding a second copy; the library sets no shell option (`.claude/context/conventions.md` → `## Shared code, and where it lives`, `## Shell assets`). No import or dependency crosses a layer boundary. The new behaviour lands with cases in `cli/test/gate-git-lib.test.mjs` and `cli/test/python-service.test.mjs`, which run in throwaway directories and read fixed files, so no `treeGuards` entry is owed (`.claude/context/conventions.md` → `## The testing bar`). The measured facts sit in `docs/`, and the package README states only its own worker count.

## Phase 2 Readiness — Ordered Fix List

No findings.
