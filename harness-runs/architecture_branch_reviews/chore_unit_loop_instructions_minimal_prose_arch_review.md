# Architecture review — chore_unit_loop_instructions_minimal_prose

## Context

Branch `chore_unit_loop_instructions_minimal_prose`, reviewed 2026-12-18 against `origin/dev`: 36 changed files in five segments (the nine instruction files in scope, the copies of shared blocks in other plugin files, the new `docs/instruction-files.md` with the re-pointed developer documents, the `cli/test/` suites, and the root `devscene.config.json` and `scripts/check-typos.sh`). 32 run-artifact files excluded from the reviewed diff. The layering holds: maintainer notes moved out of `plugin/` into `docs/`, no plugin file points at the new document, the two suites that read it have their `treeGuards` entries, and no dependency crosses a boundary in a new direction. Moving the citer lists out of the modules departs from the current text of `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`; the lessons ledger (`## Agent prose`, *"Authoring rules for maintainers live in a maintainer-facing document outside the plugin"*) and the task prompt's `## Decided` license it, and the story index quotes the conventions edits owed after the merge, so it is not a finding. Two Should Fix findings remain: one stray file, and one rule left without a home for five modules.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — State in `docs/instruction-files.md` which modules keep their own citer list _(layer: general)_
2. [ ] **Finding 1** — Delete the leftover scratch file `harness-runs/.task8_section.md` _(layer: general)_

## Should Fix

### 1. Delete the leftover scratch file `harness-runs/.task8_section.md`
→ [finding_1.md](chore_unit_loop_instructions_minimal_prose_arch_review/finding_1.md)

### 2. State in `docs/instruction-files.md` which modules keep their own citer list
→ [finding_2.md](chore_unit_loop_instructions_minimal_prose_arch_review/finding_2.md)
