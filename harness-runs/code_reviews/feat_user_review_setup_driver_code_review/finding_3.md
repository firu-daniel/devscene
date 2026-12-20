### 3. The observations module restates its own write rules for a driven round

**File:** `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes` — "the driver's sections have the same heading and no closing label follows them"
**Class:** Broken contract
**Failure:** If the user-review-fix flow's session loads `plugin/instructions/improvement_observations_instructions.md`, then it reads "the driver's sections have the same heading and no closing label follows them: leave them untouched, except for the machine-path rewrite, write under your own round label (`## Where it is written`)", which changes nothing it does.

The same file's `## Where it is written` already gives both instructions for every user-review round:

- "**The user-review-fix flow labels every write**".
- "**Leave every earlier block as it is**, the driver's `# Run driver — <UTC ISO-8601 time>` sections and its `# Task run (Phase D)` label included", followed by the two edits it allows, the machine-path rewrite among them.

The missing closing label describes the driver and gives the session nothing to do. Only the last clause is new: not logging again what a driver section already reports.

**Fix:** replace

```
On a round the run driver started, the driver's sections have the same heading and no closing label follows them: leave them untouched, except for the machine-path rewrite, write under your own round label (`## Where it is written`), and add no entry for an occurrence a driver section already reports.
```

with

```
On a round the run driver started, add no entry for an occurrence a driver section already reports.
```

Keep the sentence before it, "In the user-review-fix flow's session, ignore `Do` and run the step as this file states."
