# Architecture review — fix_driver_unpushed_commits

## Context

Branch `fix_driver_unpushed_commits`, reviewed 2026-12-24 against `origin/dev`: 63 changed files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 26 run-artifact files excluded from the reviewed diff. The branch makes a local run park when its unpushed commits change a workflow file, and keeps the refusal in a GitHub job.

Layer placement and dependency direction hold. The unpushed-path read is in `records`, the check, park and stop are in `host`, and the exit answer is in `commands`. `WORKFLOWS_DIRECTORY` moved down to `records/git_tracked.py`, and its owner's mirror header in `cli/src/remote/githubActions.ts` moved with it. The question's text is a packaged template, each new test file states its rule, and the four self-adopted copies under `scripts/` are identical to their templates. One Should Fix remains: a held push leaves GraphScene function nodes as an exception, against the node contract the flow host must keep.

`.claude/context/conventions.md` → `## Workflow files` still says the run fails in a local run too. The plan's scope register (row 26) records this as staleness for a hand edit, so it is not raised as a finding.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Return a held push from function nodes instead of raising it through GraphScene _(layer: devscene-flow-host)_

## Should Fix

### 1. A held push leaves a function node as an exception, which GraphScene's node contract reserves for a defect

→ [finding_1.md](fix_driver_unpushed_commits_arch_review/finding_1.md)
