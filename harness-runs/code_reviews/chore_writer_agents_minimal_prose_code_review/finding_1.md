### 1. A cut in `conventions-writer.md`'s corpus-fix relaxation leaves two sentences run together with no terminator

**File:** `plugin/agents/conventions-writer.md` (`## Resolved values`, the paragraph after the token table) — "the always-loaded project file `.claude/CLAUDE.md`** You still resolve no value"

Task 2 cut the clause ` — because that sibling **is** the finding's evidence.` from the end of the bold lead sentence. The sentence-ending period was part of that clause and went with it. The bold run now closes straight into the next sentence:

> `**One relaxation, on a `pass: corpus` fix only: you may read any sibling a finding names — every conventions document, and the always-loaded project file `.claude/CLAUDE.md`** You still resolve no value of your own from it, …`

No rule changes and the reader can still follow the paragraph. This is a wording defect only.

**Fix:** put the terminator inside the bold run, right after the closing backtick of `.claude/CLAUDE.md`, so the line reads:

```markdown
**One relaxation, on a `pass: corpus` fix only: you may read any sibling a finding names — every conventions document, and the always-loaded project file `.claude/CLAUDE.md`.** You still resolve no value of your own from it, and it is a **read** permission only: `## Scope` fences every write.
```

Change nothing else in the paragraph. No test pins this sentence: a `git grep` of `cli/test` for both the cut clause and the new text finds nothing. So the fix owes no test edit, and it runs no test. The full suite runs later, in the Run gates phase.
