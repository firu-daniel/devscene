### 2. The new `## Read first` entry limits the writer file to "that bullet only", while the body grades against three other writer sections

**File:** `plugin/agents/task-plan-reviewer.md` (`## Read first`) — "the **story-level background only.** bullet — that bullet only, not the whole file."

This branch adds `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` to the reviewer's `## Read first`, scoped as "that bullet only, not the whole file". It also makes the writer file an unconditional blocker input: the "— when the plan owes a `## Scope register` —" qualifier is dropped from "A cited path you cannot read is a finding, not a fallback.".

The reviewer's body still grades against other sections of that same file:

- `### Story-index structure` → the `## Scope register` bullet: "Grade its shape against `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → the `**Scope closure:**` bullet."
- `### Architecture`, "**No task targets a conventions document**": "(`${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md`, step 5's conventions-document prohibition)".
- `### Architecture`, "**No task commits a workflow edit.**": "graded against `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → the `**Workflow edits:**` item".

Read literally, "that bullet only" contradicts those three pointers. A reviewer that follows the `## Read first` limit grades the register, the conventions-document targets and the workflow park points without opening the sections that define them, which its own text forbids ("never review against a remembered format"). This is graded Should Fix rather than Must Fix because the body's pointers already name the sections to open, so no checkable wrong result follows. It was confirmed by reading only.

**Fix:** in `plugin/agents/task-plan-reviewer.md` → `## Read first`, replace

```
— that bullet only, not the whole file.
```

with

```
— that bullet up front; open any other section of that file only where this file cites it.
```

Leave the rest of the bullet, including the label "the **story-level background only.** bullet", byte-identical. No test file is edited, so the fix runs no test.
