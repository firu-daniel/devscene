# Architecture review — feat_refuse_launch_without_driver

## Context

Branch `feat_refuse_launch_without_driver`, reviewed 2026-12-24 against `origin/dev...HEAD`. The review covered 51 changed files in five groups: (1) the shipped watcher and cleanup sweep under `cli/templates/scripts/`; (2) `doctor`'s missing-environment message in `cli/src/doctor/checks.ts` and the shipped READMEs under `cli/templates/`; (3) the `cli/test/` suites, the stand-in driver in `cli/test/helpers/watcher.mjs` and the new `cli/test/watcher-refused-launch.test.mjs`; (4) the resume, status and user-review commands and the flow document under `plugin/`; (5) `devscene-flow-host/README.md`, `docs/`, `README.md` and `ROADMAP.md`. 23 run-artifact files excluded from the reviewed diff.

Headline: every change sits in the layer its conventions document gives it, and no dependency crosses a boundary the wrong way. The refusal, its record and its resume are decided in `cli/templates/scripts/autonomous-watcher.sh` alone (`planning_driver_ready`, `spawn_refused`, `record_launch_refused`, `resume_paused_run`). The plugin commands only read the registry record and write the existing `RESUME` marker, so neither shipped half reaches into the other at run time. The new registry field `launch_refused` is declared in the watcher's field list, and its one reader in another script, `cleanup-merged-worktrees.sh`, extends that script's existing single list of live statuses (`live_runs`). No configuration key, source module, CLI subcommand, shipped script or Python import was added. The new behaviour lands with its tests, and the new suite opens with the rule it enforces. Two choices were checked against what supports them and accepted:

- **The engine session's launch code and prompts stay in the watcher although no launch reaches them.** The task prompt leaves their removal to a later branch in so many words: *"Removing what no launch reaches any more … A later branch does it."*
- **The self-adopted copies under `scripts/` and `harness-runs/*/README.md` are not re-rendered here.** The task prompt does not mention them. The story index states it, no conventions document requires the copies to move in the same change except for a fixed commit subject, which this branch does not touch, and the history of `scripts/autonomous-watcher.sh` shows separate `chore: Rerender after …` commits for the earlier driver branches.

## Phase 2 Readiness — Ordered Fix List

No findings.
