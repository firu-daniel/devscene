# Skeptic Review: chore_planning_instructions_minimal_prose

## Context

Branch `chore_planning_instructions_minimal_prose`, reviewed 2026-12-18 against `origin/dev...HEAD`: the nine planning instruction files in scope, the copies of their shared blocks in the other instruction, command and flow documents, the loosened test pins, and the facts added to `docs/flow-graph-walker.md`. 43 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (8 findings) and architecture review (2 findings); the parity phase is off, so no parity review exists. The planning rounds recorded no incidental finding, and no task file carries an `**Assumption:** ` line. A read-only probe compared every quoted string, bold label and code span in the tracked files outside the run artifacts with the plugin text before and after the branch; most of its hits were generic tokens, and the ones that cite plugin text were read by hand. No test was run. Headline: no routing, gate, cap, commit call or stop condition was lost. Four small defects remain, none blocking: one instruction to the person answering a park was dropped, a guard header quotes a deleted sentence, the rewritten commit-point list says two things that are not true, and one table cell keeps a sentence whose subject the branch deleted.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Delete the leftover watcher sentence from the `<scripts_dir>` row _(layer: plugin)_
2. [ ] **Finding 2** — Update the guard header that quotes a deleted sentence _(layer: plugin, general)_
3. [ ] **Finding 3** — Correct two statements in the rewritten commit-point list _(layer: plugin)_
4. [ ] **Finding 1** — Restore what a workflow park tells the person answering it _(layer: plugin)_

## Should Fix

### 1. A workflow park no longer tells the person that an answer alone changes nothing
→ [finding_1.md](chore_planning_instructions_minimal_prose_skeptic_review/finding_1.md)

### 2. The credentials guard's header quotes a sentence this branch deleted
→ [finding_2.md](chore_planning_instructions_minimal_prose_skeptic_review/finding_2.md)

### 3. The rewritten commit-point list makes two statements that do not hold
→ [finding_3.md](chore_planning_instructions_minimal_prose_skeptic_review/finding_3.md)

### 4. A `<scripts_dir>` row keeps a sentence about watcher citations the branch removed
→ [finding_4.md](chore_planning_instructions_minimal_prose_skeptic_review/finding_4.md)
