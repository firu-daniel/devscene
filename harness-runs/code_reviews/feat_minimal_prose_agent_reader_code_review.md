# Code Review: feat_minimal_prose_agent_reader

## Context

**Branch:** `feat_minimal_prose_agent_reader`
**Date:** 2026-12-18
**Reviewed:** the whole branch diff against `origin/dev`: ten files under `plugin/` (eight agent definitions, `plugin/commands/analyze.md`, `plugin/instructions/finding_grades.md`) and `cli/test/direct-instruction-corpus.test.mjs`. 14 run-artifact files excluded from the reviewed diff.

The reader definition is byte-identical in all ten plugin files and in the suite's `READER` constant, confirmed with `git grep -cF` on the full text. The refusal of a maintainer as the reader follows it in the five files that grade added or planned prose. The general test paragraph, the grades and the trigger tables are unchanged. The copies in the reviewers that also load `finding_grades.md` are what the task prompt asks for ("identical in every file that carries a copy of it"), so they are not a finding. The suite's existing `treeGuards` entries cover every file it reads. This review read the two corpus suites and ran neither; whether they pass is the Run gates phase's to establish. The Pass 0 sweep exited `0` with no hits, so no finding came from it, and the diff adds no exported symbol. `phases.parity` is `false`. The per-unit findings folder the dispatch names does not exist, so nothing was carried over. Two findings remain: the definition can be read as covering the project's root instruction file, and one insertion separates a sentence from what it refers to.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Put the plan reviewer's fix sentence back beside its Must Fix _(layer: plugin)_
2. [ ] **Finding 1** — Exempt the project's root instruction file from the reader definition _(layer: plugin, cli)_

---

## Should Fix

### 1. The reader definition can be read as covering the project's root instruction file
→ [finding_1.md](feat_minimal_prose_agent_reader_code_review/finding_1.md)

---

## Nice to Have

### 2. The plan reviewer's fix sentence is separated from the Must Fix it belongs to
→ [finding_2.md](feat_minimal_prose_agent_reader_code_review/finding_2.md)
