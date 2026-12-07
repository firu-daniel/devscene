### 1. The reviewer's Context Must Fix always prescribes "move the text to the owning per-task file", which is the wrong fix for most of the criteria it grades

**File:** `plugin/agents/task-plan-reviewer.md` (`### Story-index structure (against `sample_story_plan.md` — Must Fix when missing)`, the `## Context` bullet) — "and its `**Fix:**` moves the text to the owning per-task file"
**Class:** Wrong action from operative text
**Failure:** If `task-plan-reviewer` grades a story index whose `Top risks:` is written as a bullet list, then the `**Fix:**` this bullet requires tells `task-plan-writer` to move that list into a per-task file, and the writer, applying it in `## Revision mode`, leaves an index with no `Top risks:` paragraph.

The bullet makes a Context breach of **any** criterion in `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet, a Must Fix. It also fixes that finding's remedy for every case: "its `**Fix:**` moves the text to the owning per-task file". That remedy fits only one kind of breach: text about one task, or a contract between tasks. Several criteria the writer's bullet states have no owning per-task file:

- **`Top risks:` written as a list.** The bullet says "2–3 sentences, never a list". Moving the list out of the index removes the index's `Top risks:`, which is the thing the writer's bullet requires.
- **A Context over the 500-word cap made only of story-level background.** No task owns that text, so the reviewer cannot write the required `**Fix:**`. The remedy is to trim the Context in place, which is what the writer's own `## Revision mode` already does ("trim any Context text the round's edits leave over step 7 (a)'s cap").
- **A required `Manual setup required:` list missing.** The remedy is to add the list to the Context, not to move anything.

Followed literally, the reviewer either writes a `**Fix:**` the writer cannot apply, or one that removes required index content. The writer applies the round's Must Fix items as written (`plugin/agents/task-plan-writer.md` → `## Revision mode`, "apply its Must Fix items").

This was confirmed by reading only. The two agent files were read side by side, and no planning round was run against a list-shaped `Top risks:`.

**Fix:** in `plugin/agents/task-plan-reviewer.md` → `### Story-index structure`, in the `## Context` bullet, replace

```
and its `**Fix:**` moves the text to the owning per-task file.
```

with

```
and its `**Fix:**` moves text about one task, or a contract between tasks, to the owning per-task file and otherwise rewrites or trims the Context in place.
```

Change nothing else in the bullet. The label "the **story-level background only.** bullet" and the two Should Fix exceptions stay byte-identical. This edit adds no grading phrase, so the `### Must Fix triggers` row `### Story-index structure | Broken contract` still covers the line. No test file is edited, so the fix runs no test.
