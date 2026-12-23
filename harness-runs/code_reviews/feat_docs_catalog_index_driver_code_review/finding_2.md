### 2. `docs/watcher.md` points to two decision sections for a docs catalog run and leaves out the new third one

**File:** `docs/watcher.md` (**The sequence for a docs catalog run.**, its closing paragraph) — "the decisions and their reasons are `docs/flow-graph-walker.md`"

The paragraph now names the suites for the `INDEX` and for the end-of-run checks. It still sends the reader to `### The start of a docs catalog run` and `### A docs catalog run's documents` alone for the decisions. This branch recorded the decisions about the `INDEX`, the end-of-run checks and the owed-checks classification in a section of their own, `docs/flow-graph-walker.md` → `### A docs catalog run's index and end`.

**Fix:** replace the end of that sentence

```
the decisions and their reasons are `docs/flow-graph-walker.md` → `### The start of a docs catalog run` and `### A docs catalog run's documents`.
```

with

```
the decisions and their reasons are `docs/flow-graph-walker.md` → `### The start of a docs catalog run`, `### A docs catalog run's documents` and `### A docs catalog run's index and end`.
```
