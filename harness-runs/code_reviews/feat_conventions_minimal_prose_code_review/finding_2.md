### 2. Check (18) restates the `target: sweep` table exclusion that the sweep run list already states

**File:** `plugin/agents/conventions-reviewer.md` (`## What to verify`, check 18's first bullet) — "On `target: sweep`, the `## Sweep rows` table is never this finding either."
**Class:** Broken contract
**Failure:** If `conventions-reviewer` loads `conventions-reviewer.md`, then it reads "On `target: sweep`, the `## Sweep rows` table is never this finding either.", which changes nothing it does. The `target: sweep` run list in the same file already says "**(18)** reads every line outside `## Sweep rows`."

This branch adds both sentences to `conventions-reviewer.md`. The run-list bullet under *"On `target: sweep`, checks (1)–(15) run as the writer's `## The sweep document` reads them"* already limits check (18) to the lines outside `## Sweep rows`. That bullet follows the form of its neighbour, "**(2)** grades the rule block between …". The second sentence, inside check (18), excludes the same table a second time. It gives the agent no new behaviour and no edge case, so it is text beyond what the reader must do in an agent file (`finding_grades.md` → `## Calibration`).

**Fix:** in `plugin/agents/conventions-reviewer.md`, check 18's first bullet, replace:

```
   - The text that section exempts is never this finding; take its exemptions from it. On `target: sweep`, the `## Sweep rows` table is never this finding either.
```

with:

```
   - The text that section exempts is never this finding; take its exemptions from it.
```

Keep the run-list bullet `   - **(18)** reads every line outside `## Sweep rows`.` as it is.
