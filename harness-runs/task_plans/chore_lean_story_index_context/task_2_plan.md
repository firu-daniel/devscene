### Task 2 — Grade task-level detail and an over-cap Context as Must Fix in the plan reviewer

**Goal:** Make `plugin/agents/task-plan-reviewer.md` grade a story index whose `## Context` breaks the writer's Context bullet as a Must Fix, and make its Must Fix entries send one task's behaviour to that task's file rather than to Context.

**Depends on:** Task 1. It rewrites `plugin/agents/task-plan-writer.md` → `## Process` step 7 (a) so that its `## Context` bullet opens `` - `## Context` — **story-level background only.** ``. That bullet is the only place the 500-word cap, its `awk` counting command and the three places a task may be named are written. This task cites the bullet by that label and restates none of the three; restating them would put one rule in two agent definitions without a static check, which `harness-runs/lessons.md` → `## Agent prose` forbids ("When a change makes agent definitions state one rule in two places…").

### Targets

- `plugin/agents/task-plan-reviewer.md` — `## Read first`, `## Process` step 2, `### Story-index structure`, and the `## Output contract` round-file template.

**Work:**

- [ ] `### Story-index structure`, the `## Context` bullet: grade `## Context` against `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet. Run that bullet's word-count command on `story_path`. A Context the bullet does not admit (over its cap, naming a task outside the places it allows, stating one task's work or a contract between tasks, or a `Top risks:` written as a list or past three sentences) is a Must Fix naming the story index, and its `**Fix:**` moves the text to the owning per-task file. Keep these as they are: a missing `Top risks:` stays a Should Fix, and index-level `### Sources of truth` / `### Targets` stays a Should Fix. The line stays under `### Story-index structure`, so the existing `` `### Story-index structure` `` → Broken contract row of `### Must Fix triggers` covers it. Add no trigger row.
- [ ] `## Read first`: add the writer's step 7 (a) **story-level background only.** bullet as a read, that bullet only and not the whole file. In the **A cited path you cannot read** paragraph, make `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` an unconditional read (today it is read only "when the plan owes a `## Scope register`"), because every index is now graded against it. No new line in `## Read first` carries a grading phrase.
- [ ] `## Process` step 2, the converging variants: the `### Story-index structure` check also runs when the round's changes touch `## Context`.
- [ ] `## Output contract`, the fenced round-file template: extend the `**Fix:**` placeholder so a change to one task's behaviour names that task's file and never the story index's `## Context`. The text is inside the fence, so the corpus guard does not parse it.

**Verification:**

- `grep -n 'story-level background only' plugin/agents/task-plan-reviewer.md` hits the `### Story-index structure` bullet and the `## Read first` line. The label is byte-identical to the one in `plugin/agents/task-plan-writer.md`: `grep -c` on both files finds it.
- `grep -n '500' plugin/agents/task-plan-reviewer.md` finds no cap figure, and no `awk` command appears in the file: the cap and the command are cited, not restated.
- The `### Must Fix triggers` table is unchanged (`git diff` shows no `|` row added or edited).
