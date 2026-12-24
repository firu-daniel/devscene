# Architecture review — feat_driver_for_every_headless_run

## Context

Branch `feat_driver_for_every_headless_run`, reviewed 2026-12-24 over `git diff origin/dev...HEAD`: 48 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 27 run-artifact files excluded from the reviewed diff. The branch removes the setting `execution.scriptDrivenPlanning`, so every headless launch asks for the run driver. The layering holds. The key leaves the four files of the configuration contract together (`schemas/devscene.config.schema.json`, `cli/src/config/model.ts`, `cli/src/config/check.ts`, `docs/config.md` §5), and its shell reader and TypeScript reader go with it. The list of removed settings has one owner, `cli/src/config/check.ts` → `REMOVED_SETTINGS`; `cli/src/commands/config.ts` asks it through `removedSettingWritten` and spells no key, and the import points from the command to the configuration area. The watcher still launches the driver only through `hr_flow_host_exec`, no import crosses between `cli/`, `plugin/` and the Python packages, and no Python source changed. Both new suites carry the required header, drive the compiled CLI on throwaway fixtures and need no `treeGuards` entry. Two deviations were checked against their source, the task prompt's `## Done when`, and it licenses both: the structural check accepts a leftover key the schema rejects, and `doctor` fails on an unbuilt driver environment although a run then falls back to an engine session.

## Phase 2 Readiness — Ordered Fix List

No findings.
