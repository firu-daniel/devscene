# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` still leaves the corpus-pass disjointness sentence naming `(1)–(17)`.** This is a repeat of round 0's Should Fix 1. The revision did not touch it, and writers do not act on Should Fix items. `plugin/agents/conventions-reviewer.md` → `## The corpus pass — what to verify` opens: "The ids below are `C1`–`C6`, a space disjoint from (1)–(17), so no corpus-check finding can be read as a document-pass check." Task 4's Work bullet changes only the `C1`–`C6` half ("change `The ids below are `C1`–`C6`` to `` `C1`–`C7` ``"). It also renumbers the document pass to `**Checks (1)–(18) below are the document pass's**`. After both edits, the sentence names a document-pass range one check short of the one the same file declares. The new check (18) also falls outside the stated disjoint space, which the new `C7`/(18) disjointness clause relies on. **Fix:** in that Work bullet, also change `(1)–(17)` to `(1)–(18)` in the same sentence, and add a Verification grep confirming that `(1)–(17)` no longer appears in `plugin/agents/conventions-reviewer.md`. This is graded Should Fix, not Must Fix, because it is a stale range inside one plugin file rather than a layering, dependency or accompanying-set violation (`.claude/context/plugin.md` → `## Writing agent prose`, "Each rule is stated once").
