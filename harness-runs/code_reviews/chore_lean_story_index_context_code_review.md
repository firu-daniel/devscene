# Code Review: chore_lean_story_index_context

## Context

**Branch:** `chore_lean_story_index_context`
**Date:** 2026-12-07
**Reviewed:** the whole branch diff against `origin/dev`: 8 files, all under `plugin/` (the `plugin` layer). They are `plugin/agents/task-plan-writer.md` (step 7 (a)'s **story-level background only.** bullet and its 500-word `awk` cap, step 7 (b)'s self-containment wording, a step 8 self-check, and a `## Revision mode` rule), `plugin/agents/task-plan-reviewer.md` (a `## Read first` pointer, the `### Story-index structure` Context grade, the converging-mode variant and the round-file `**Fix:**` template), `plugin/instructions/task_plan_writing_instructions_autonomous.md` (where a `> Assumption:` goes), `plugin/samples/sample_story_plan.md` (Context trimmed from two extra paragraphs to 217 words), `plugin/samples/sample_task_plan.md`, and the three `plugin/samples/sample_story/task_<N>_plan.md` blockquotes. It was read against the task prompt, the story index and its Scope register. 12 run-artifact files excluded from the reviewed diff.

**Headline.** The branch delivers the prompt's leads. The cap is stated once in the writer and cited by label from the reviewer and the sample, and that label is byte-identical in all three places. The rules removed from the sample Context ("components stay small", the reference screenshot, the `RecentSearchRecord` keys) were already carried by `plugin/samples/sample_story/task_1_plan.md` and `task_2_plan.md`. The sample's three `Top risks:` entries keep their order, so the ordinal citations in `task_1_plan.md`, `task_3_plan.md`, `task_2_plan.md` and `plugin/samples/sample_code_review.md` still resolve. A grep found no stale "plus the index `## Context`" self-containment wording left in the task-plan family. `Bash(awk:*)` is in `cli/templates/claude/settings.autonomous.json`, so the word-count command can be allow-listed. The `awk` command counts 217 words for the sample Context and 443 for this branch's own index. **Tests:** the branch creates or edits no test file. This review ran no suite; whether the tree guards over `plugin/**/*.md` and `plugin/agents/*.md` pass is for the Run gates phase to establish. **Pass 0 sweep:** `review-sweep.sh` exited 0 with 0 hits, so 0 became findings. Half (b), the new-exported-symbol caller check, has nothing to check: the diff is prose and adds no exported symbol. **Pass 2:** the per-task findings root `harness-runs/task_plan_point_reviews/chore_lean_story_index_context_task_plan/` does not exist (per-unit review was off), so there was nothing to carry over. No planning round recorded an incidental finding. **Parity:** `phases.parity` is `false`, so it was not checked. One Must Fix remains: the reviewer's new Context grade prescribes a single fix shape that is wrong for most of the criteria it grades.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Let the reviewer's Context Must Fix trim or rewrite in place when no task owns the text _(layer: plugin)_
2. [x] **Finding 2** — Stop the reviewer's `## Read first` writer pointer from barring the other writer sections its body cites _(layer: plugin)_
3. [ ] **Finding 3** — Align the writer's step 8 self-check with step 7 (a)'s "by number" rule _(layer: plugin)_

---

## Must Fix

### 1. The reviewer's Context Must Fix always prescribes "move the text to the owning per-task file", which is the wrong fix for most of the criteria it grades
→ [finding_1.md](chore_lean_story_index_context_code_review/finding_1.md)

---

## Should Fix

### 2. The new `## Read first` entry limits the writer file to "that bullet only", while the body grades against three other writer sections
→ [finding_2.md](chore_lean_story_index_context_code_review/finding_2.md)

---

## Nice to Have

### 3. The writer's step 8 self-check says Context "names no task", while step 7 (a) restricts only naming a task by number
→ [finding_3.md](chore_lean_story_index_context_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None. `phases.parity` is `false`, so there is no reference implementation to diverge from.
