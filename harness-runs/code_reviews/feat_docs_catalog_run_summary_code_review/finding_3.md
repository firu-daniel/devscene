### 3. Cite the new decision section from the watcher document

**File:** `docs/watcher.md` → **The sequence for a docs catalog run.**, its closing paragraph — "the decisions and their reasons are `docs/flow-graph-walker.md` → `### The start of a docs catalog run`, `### A docs catalog run's documents` and `### A docs catalog run's index and end`"

The branch adds the decisions about the run's section to `docs/flow-graph-walker.md` → `### A docs catalog run's section of the run summary`. It also edits this closing paragraph of `docs/watcher.md`, adding the two new suites, but leaves the list of decision sections at the earlier three.

The list is now incomplete, and its last item sends the reader to a statement that no longer holds. `### A docs catalog run's index and end` says a finished checklist is `paused` / `unfinished` only where a check is configured. The new section supersedes that, and steps 6 and 8 of this same sequence describe the new behaviour.

**Fix:** in that sentence, replace

```markdown
`### The start of a docs catalog run`, `### A docs catalog run's documents` and `### A docs catalog run's index and end`.
```

with

```markdown
`### The start of a docs catalog run`, `### A docs catalog run's documents`, `### A docs catalog run's index and end` and `### A docs catalog run's section of the run summary`.
```

Change nothing else in the paragraph.
