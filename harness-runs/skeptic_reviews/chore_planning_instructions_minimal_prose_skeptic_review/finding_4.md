### 4. A `<scripts_dir>` row keeps a sentence about watcher citations the branch removed

**File:** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` (`## Resolved values`, the `<scripts_dir>` row) — "is likewise named bare"

**Grade:** Should Fix. The sentence predates the branch, but the branch edited this cell and removed everything the sentence refers to.

**Problem:** The cell now reads:

> `scriptsDir` — the directory the wrapper scripts this file invokes by path live in. The watcher, named here only as a *citer* of this file's anchors and never invoked by it, is likewise named bare.

Two cuts on this branch left the second sentence without a subject:

- The sentence before it, about the commit script being named by its destination path, was deleted, so "likewise" compares with nothing.
- The closing paragraphs that discussed `autonomous-watcher.sh` as a possible citer of this file's anchors were deleted. The file no longer names that script at all (`grep -c 'autonomous-watcher.sh'` prints `0`). Its remaining mentions of the watcher describe parking, pausing and resuming, not citing.

The orchestrator reading this row resolves no path from the sentence. The task prompt requires a kept sentence to have a named reader who needs it, and this one has none. Code review finding 7 cut the guard-hook sentence from three other `<scripts_dir>` rows for the same reason and did not cover this file.

**Fix:** delete this sentence, so the cell ends at "live in.":

```markdown
 The watcher, named here only as a *citer* of this file's anchors and never invoked by it, is likewise named bare.
```
