# Architecture review — chore_review_qa_docs_instructions_minimal_prose

## Context

Branch `chore_review_qa_docs_instructions_minimal_prose`, reviewed 2026-12-19 against `origin/dev`. The diff covers 39 files in three layers: `plugin` (agents, commands and instruction files cut to the minimal-prose bar), `cli` (two corpus test suites) and `general` (`docs/instruction-files.md`, `devscene.config.json`). 31 run-artifact files excluded from the reviewed diff. The layering holds. Maintainer notes and citer lists moved out of the plugin's instruction files into `docs/instruction-files.md`, the home `.claude/context/plugin.md` gives them. The two suites that read the moved lists follow them there, and both have their `treeGuards` entries. No import or runtime dependency crosses a layer boundary. The headings and labels that other files cite in the changed files still resolve, and the five moved lists match the plugin files that cite each module. One finding, a Should Fix: one moved list is called closed for every document while two files outside the plugin cite the module. `.claude/context/plugin.md` still describes the removed `## Who may cite this` sections; the story plan records that edit as owed by hand after the merge, so it is not a finding here.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Correct the closed claim on the `untrusted_input.md` citer list _(layer: general)_

## Should Fix

### 1. The `untrusted_input.md` citer list is called closed for every document, but two files outside it point at the module

→ [finding_1.md](chore_review_qa_docs_instructions_minimal_prose_arch_review/finding_1.md)
