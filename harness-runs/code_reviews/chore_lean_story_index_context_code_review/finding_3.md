### 3. The writer's step 8 self-check says Context "names no task", while step 7 (a) restricts only naming a task by number

**File:** `plugin/agents/task-plan-writer.md` (`## Process` → step 8, the new bullet) — "and names no task outside the three places that bullet allows"

Step 7 (a)'s **story-level background only.** bullet says "Name a task by number only in `Top risks:`, in `Manual setup required:` and in a ship-order exception." That is a rule about task **numbers**. The step 8 self-check this branch adds rewords it as "names no task outside the three places that bullet allows". Read literally, that is broader: it would also catch a description of the task cut with no number in it.

The sample this branch trims does exactly that. Its Context says "the stored record and its read path, then the panel that renders them … The catch-all task is last", which step 7 (a) allows (`plugin/samples/sample_story_plan.md` → `## Context`). The reviewer grades only "by any criterion it [the bullet] states", so the two agents would disagree on such text. This is a wording mismatch with no gate behind it.

**Fix:** in `plugin/agents/task-plan-writer.md` → `## Process` → step 8, replace

```
and names no task outside the three places that bullet allows;
```

with

```
and names no task by number outside the three places that bullet allows;
```

No test file is edited, so the fix runs no test.
