### 3. The rewritten commit-point list makes two statements that do not hold

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`) — "On any other point, the cited heading states what a refusal does." and "Every point pushes in the same call as its commit."

**Grade:** Should Fix. The correct rules are in the files that own each commit point, so no step fails.

**Problem:** This branch replaced 21 numbered entries with a short list and two general statements. Each statement is false for one entry.

1. **The dispatch-additions record.** The list says that, for a point not marked `gate`, the cited heading states what a refusal does. This entry cites `dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`. That section covers when the record is written and resume safety, and says nothing about a refused commit. The rule is in the same file's `## Commit mechanics`: after an exit 1, 2 or 4 on an already-tracked record, revert the added block with the file tool. The old entry 10 stated that revert and cited `## Commit mechanics` for it.
2. **The watcher's prompt commit.** The list says every point pushes in the same call as its commit, with the docs flows' commits as the only exception. The first entry in the list is also an exception: `cli/templates/scripts/autonomous-watcher.sh`, at `THE COMMIT DECISION`, commits with `watcher_commit` and then runs `"$PUSH_BRANCH"` separately. Its comment says "The push is a SEPARATE statement".

The other entries were checked against the headings they cite, as far as this review read those sections, and no further mismatch was found.

**Fix:** two replacements in that section.

In the dispatch-additions entry, replace

```markdown
→ `## Write point — once per phase, never per dispatch`.
- The run reports record,
```

with

```markdown
→ `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- The run reports record,
```

In the closing paragraph, replace

```markdown
Every point pushes in the same call as its commit. The exception is the docs flows' free-form commits,
```

with

```markdown
Every point the session commits pushes in the same call as its commit. The exception is the docs flows' free-form commits,
```

Leave the section heading byte-identical: other files cite it.
