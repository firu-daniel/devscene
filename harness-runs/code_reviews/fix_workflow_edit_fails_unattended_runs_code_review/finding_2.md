### 2. "The one carve-out" in the conventions reviewer's check (13) is now followed by a second one

**File:** `plugin/agents/conventions-reviewer.md` (`## What to verify`, check 13 **No process rule.**): "**The one carve-out, and it applies only when `target` is `conventions`:**"

Task 6 added a second carve-out to the end of check (13): *"**The second carve-out is the workflow-edit rule**, in the document check (17) says owes it and nowhere else."* The first carve-out's lead-in still says *"The one carve-out, and it applies only when `target` is `conventions`"*. So the check now introduces a carve-out as "the one" and then gives a second, and the second carve-out does not share the first's `target: conventions` condition: the owning document may be a layer document. The words *"in the document check (17) says owes it"* make the scope recoverable, so this is a wording fix only.

**Fix:** in check 13, replace

```markdown
**The one carve-out, and it applies only when `target` is `conventions`:**
```

with

```markdown
**The first carve-out, and it applies only when `target` is `conventions`:**
```

Change nothing else in the check. Leave the conventions writer's matching *"**The carve-out is the commit-message policy**"* (`plugin/agents/conventions-writer.md`, `## The document` → **Never a process rule.**) as it is. It does not say "one", and its follow-on *"**The second carve-out is the workflow-edit rule:**"* already reads correctly beside it. `cli/test/workflow-park-point-corpus.test.mjs` does not assert on this line, so the fix runs no test.
