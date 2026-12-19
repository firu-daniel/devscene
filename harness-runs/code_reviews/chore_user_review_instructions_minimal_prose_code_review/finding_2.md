### 2. Cut the sentence that repeats where the dispatch-cap halt goes

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` → ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` — "The `MAX_TOTAL_DISPATCHES` hit does go through `<escalate>`."
**Class:** Broken contract
**Failure:** If the unattended orchestrator loads `user_review_fixes_instructions_autonomous.md`, then it reads "The `MAX_TOTAL_DISPATCHES` hit does go through `<escalate>`.", which changes nothing it does.

This branch rewrote the paragraph and kept this sentence in a shorter form. Three other statements already give the same answer:

- the same subsection's `<escalate>` bullet, written by this branch: "every other point where the core, a section it cites, or `## Override L` below names it";
- `plugin/instructions/user_review_fixes_instructions_core.md` → `## Safety contract — applies before EVERY Agent dispatch` step 2, "Report the blocker via `<escalate>`";
- the same core's `## Stop conditions (halt and do NOT continue)`, "halt as `## Safety contract` step 2 words it, through `<escalate>`".

The plan's table of kept text (`task_13_plan.md`) names no reader for the sentence, which the task prompt requires. The second planning round raised the same point and it was not acted on. This branch also cut the matching sentence from the fix-plan fork.

**Fix:** replace

```markdown
**Neither binding reaches a STOP-file halt.** The `MAX_TOTAL_DISPATCHES` hit does go through `<escalate>`.
```

with

```markdown
**Neither binding reaches a STOP-file halt.**
```

**Verification:** `grep -n 'does go through' plugin/instructions/user_review_fixes_instructions_autonomous.md` prints nothing, and the two core sites quoted above still name `<escalate>`.
