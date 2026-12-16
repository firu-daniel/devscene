# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` leaves the corpus-pass disjointness sentence naming `(1)–(17)`.** `plugin/agents/conventions-reviewer.md` → `## The corpus pass — what to verify` opens: "The ids below are `C1`–`C6`, a space disjoint from (1)–(17), so no corpus-check finding can be read as a document-pass check." Task 4 changes only the `C1`–`C6` half of that sentence (its Work bullet "change `The ids below are `C1`–`C6`` to `` `C1`–`C7` ``"). It also renumbers the document pass to `**Checks (1)–(18) below are the document pass's**`. After both edits, the sentence names a document-pass range one check short of the one the same file declares. Fix: in that Work bullet, also change `(1)–(17)` in the same sentence to `(1)–(18)`, and add a Verification grep confirming that `(1)–(17)` no longer appears in `plugin/agents/conventions-reviewer.md`. This is plan structure rather than layering, so it is not graded Must Fix here (`.claude/context/plugin.md` → `## Writing agent prose`, "Each rule is stated once").

## Nice to Have

1. **`task_7_plan.md` registers the guard over `plugin/agents/*.md`.** The test Task 6 adds reads six named agent files, so the glob selects the guard on every agent edit. That breadth matches the existing `plugin/agents/*.md` entries and passes `harness-runs/lessons.md` → `## Tests and tree guards` (scope register row 60). Listing the six files instead would select the guard only when one of them changes. This is optional.
