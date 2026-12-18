# Architecture review — feat_minimal_prose_agent_reader

## Context

Branch `feat_minimal_prose_agent_reader`, reviewed 2026-12-18 against `origin/dev`: 11 changed files, ten under `plugin/` (eight agent definitions, `plugin/commands/analyze.md`, `plugin/instructions/finding_grades.md`) and one under `cli/` (`cli/test/direct-instruction-corpus.test.mjs`). 13 run-artifact files excluded from the reviewed diff. The change respects the declared layering. The reader definition sits in the `plugin` layer, which owns agent prose, and its static check sits in `cli/test/`, reading plugin files only as read-only text. No file is added and no import crosses a layer boundary. The definition is one wording in every copy, as `.claude/context/plugin.md` → `## Writing agent prose` requires of a block several assets carry. The copies in the three diff reviewers and the task-plan reviewer, which also load `finding_grades.md`, are licensed by the task prompt's `## Done when` ("Every copy of the bar names the agent that runs the file as the reader"). `finding_grades.md` gains no new citer, so its `## Who may cite this` list still holds. The edited suite's existing `treeGuards` entries in `devscene.config.json` already cover every file it reads. This review read the suite and did not run it.

## Phase 2 Readiness — Ordered Fix List

No findings.
