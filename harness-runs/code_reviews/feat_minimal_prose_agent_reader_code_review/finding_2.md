### 2. The plan reviewer's fix sentence is separated from the Must Fix it belongs to

**File:** `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)`, the bullet opening `- **No text without a reader.**` — "never clears that text. Its fix drops that text"

Before this branch, "Its fix drops that text…" directly followed "is a **Must Fix** naming the task file and the bullet.", so "Its" meant that Must Fix. The definition and the refusal sentence now stand between the two, and "Its" follows a sentence about naming a maintainer. This is sentence order only; the rule and its grade are unaffected.

**Fix:** in that bullet, move this sentence, unchanged:

```text
Its fix drops that text or gives the instruction that replaces it, and moves behaviour worth recording to the project's documentation or the code.
```

Place it directly after `is a **Must Fix** naming the task file and the bullet.` and before `The reader of an agent, command or instruction file is the agent that runs it`.

The bullet then reads in this order: the Must Fix sentence, the fix sentence, the reader definition, the refusal sentence, and `Background the task gives its implementer is not a finding.` Keep the bullet on one line, with the refusal sentence directly after the definition: `cli/test/direct-instruction-corpus.test.mjs` (`checkReader`) requires both.

**Verification:** `git grep -nF "naming the task file and the bullet. Its fix drops that text" -- plugin/agents/task-plan-reviewer.md` prints one line.
