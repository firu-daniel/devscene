### 1. The conventions reviewer's corpus pass still calls the document-pass id space `(1)–(16)` after check (17) was added

**File:** `plugin/agents/conventions-reviewer.md` (`## The corpus pass — what to verify`): "a space disjoint from (1)–(16)"

Task 6 added check **(17)** (*"The workflow-edit rule is where it is owed."*) to `## What to verify` and moved that section's opening line to *"Checks (1)–(17) below are the document pass's"*. The first paragraph of `## The corpus pass — what to verify` was not updated. It still reads:

> The ids below are `C1`–`C6`, a space disjoint from (1)–(16), so no corpus-check finding can be read as a document-pass check.

The document-pass ids now run to (17), so the stated range is stale and disagrees with the `Checks (1)–(17)` line at the top of the previous section. No step fails because of it: the `C` ids still cannot collide with a numeric id. That makes it a stale count rather than a Must Fix (`${CLAUDE_PLUGIN_ROOT}/instructions/finding_grades.md` → `## Never a Must Fix on its own`). It was confirmed by reading the file and by `grep -n '(1)–(16)' plugin/agents/conventions-reviewer.md`, whose only hit is this line.

**Fix:** in that sentence, replace `(1)–(16)` with `(1)–(17)`:

```markdown
The ids below are `C1`–`C6`, a space disjoint from (1)–(17), so no corpus-check finding can be read as a document-pass check.
```

Leave the same paragraph's *"runs (1)–(15) ids on this axis"* and the `**Disjointness — do not re-run checks (1)–(15)**` line as they are. Those ranges deliberately cover checks (1)–(15) only, because (16) is sweep-only and (17) is document-pass-only. No test reads this sentence, so the fix runs no test.
